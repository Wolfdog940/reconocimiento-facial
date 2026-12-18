// @vitest-environment node
import { it, expect } from "vitest";
import { readFileSync, existsSync, globSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { parse } from "@babel/parser";
function parseModule(file) {
  return parse(readFileSync(file, "utf8"), {
    sourceType: "module",
    plugins: ["jsx"],
  }).program.body;
}
function check(node, names) {
  if (node.type === "JSXText") {
    expect(node.value.trim()).toBe("");
    return;
  }
  expect(["JSXFragment", "JSXElement"]).toContain(node.type);
  if (node.openingElement) {
    const tag = node.openingElement.name.name;
    expect(["div", ...names]).toContain(tag);
    expect(node.openingElement.attributes).toHaveLength(0);
  }
  for (const child of node.children) check(child, names);
}
const pages = globSync("src/*/pages/*.jsx");
it("mantiene las tres páginas por funcionalidad", () =>
  expect(pages.length).toBeGreaterThanOrEqual(3));
it.each(pages)("%s solo compone componentes de su propia carpeta", (file) => {
  const nodes = parseModule(file);
  const page = nodes.pop();
  const names = [];
  for (const n of nodes) {
    expect(n.type).toBe("ImportDeclaration");
    expect(n.source.value).toMatch(/^\.\.\/components\/(\w+)\/\1$/);
    expect(n.specifiers).toHaveLength(1);
    expect(n.specifiers[0].type).toBe("ImportDefaultSpecifier");
    expect(existsSync(resolve(dirname(file), n.source.value + ".jsx"))).toBe(
      true,
    );
    names.push(n.specifiers[0].local.name);
  }
  expect(page.type).toBe("ExportDefaultDeclaration");
  expect(page.declaration.type).toBe("FunctionDeclaration");
  expect(page.declaration.params).toHaveLength(0);
  const body = page.declaration.body.body;
  expect(body).toHaveLength(1);
  expect(body[0].type).toBe("ReturnStatement");
  check(body[0].argument, names);
});
it("las piezas superiores son independientes y cada área las utiliza", () => {
  for (const file of globSync("src/components/*/*.jsx")) {
    expect(existsSync(file.replace(".jsx", ".css"))).toBe(true);
    for (const node of parseModule(file).filter(
      (n) => n.type === "ImportDeclaration",
    )) {
      expect(node.source.value).not.toMatch(
        /(services|store|router|access|recognition|registration|people)\//,
      );
    }
  }
  for (const feature of ["recognition", "registration", "people", "access"]) {
    const imports = globSync("src/" + feature + "/components/*/*.jsx").flatMap(
      (f) =>
        parseModule(f)
          .filter((n) => n.type === "ImportDeclaration")
          .map((n) => n.source.value),
    );
    expect(
      new Set(imports.filter((s) => s.startsWith("../../../components/"))).size,
    ).toBeGreaterThanOrEqual(3);
  }
});
it("ningún componente hace peticiones de red directamente", () => {
  for (const file of globSync("src/**/*.jsx"))
    expect(readFileSync(file, "utf8")).not.toMatch(
      /\b(fetch|WebSocket|EventSource)\s*\(/,
    );
});
