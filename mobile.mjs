// Entrada de prueba para Safari. Solo expone la aplicación compilada y el certificado público.
import { createServer } from "node:https";
import { createServer as httpServer, request } from "node:http";
import { BlockList } from "node:net";
import { readFileSync } from "node:fs";
import { join } from "node:path";

const [ip, subnet, prefix, directory] = process.argv.slice(2);
const load = (name) => readFileSync(join(directory, name));
const allowed = new BlockList();
allowed.addSubnet(subnet, Number(prefix));
const host = ip + ":8443";
function valid(req) {
  return (
    allowed.check(req.socket.remoteAddress) &&
    req.headers.host === host &&
    (!req.headers.origin || req.headers.origin === "https://" + host) &&
    req.url.startsWith("/") &&
    !req.url.startsWith("//")
  );
}
function upstream(req, ws = false) {
  const headers = { host, "x-forwarded-proto": "https" };
  for (const key of [
    "cookie",
    "accept",
    "content-type",
    "origin",
    "last-event-id",
    "user-agent",
    "sec-websocket-key",
    "sec-websocket-version",
    "sec-websocket-protocol",
  ]) {
    if (req.headers[key]) headers[key] = req.headers[key];
  }
  if (ws)
    Object.assign(headers, { connection: "Upgrade", upgrade: "websocket" });
  return request({
    hostname: "127.0.0.1",
    port: 8000,
    path: req.url,
    method: req.method,
    headers,
  });
}
const site = createServer(
  { key: load("server.key"), cert: load("server.pem"), minVersion: "TLSv1.2" },
  (req, res) => {
    if (!valid(req)) return res.writeHead(403).end();
    const proxy = upstream(req);
    proxy.on("response", (reply) => {
      res.writeHead(reply.statusCode, reply.headers);
      reply.on("error", () => res.destroy());
      reply.pipe(res);
    });
    res.on("close", () => proxy.destroy());
    proxy.on("error", () => {
      if (!res.headersSent) res.writeHead(502);
      res.end();
    });
    req.pipe(proxy);
  },
);
site.on("upgrade", (req, socket, head) => {
  if (!valid(req) || req.url !== "/api/video" || req.method !== "GET")
    return socket.destroy();
  const proxy = upstream(req, true);
  proxy.on("upgrade", (reply, remote, buffer) => {
    socket.write(
      "HTTP/1.1 101 Switching Protocols\r\nConnection: Upgrade\r\nUpgrade: websocket\r\nSec-WebSocket-Accept: " +
        reply.headers["sec-websocket-accept"] +
        "\r\n\r\n",
    );
    if (buffer.length) socket.write(buffer);
    if (head.length) remote.write(head);
    remote.on("error", () => socket.destroy());
    remote.on("close", () => socket.destroy());
    socket.on("close", () => remote.destroy());
    remote.pipe(socket).pipe(remote);
  });
  proxy.on("response", (reply) => {
    reply.resume();
    socket.end(
      "HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\nConnection: close\r\n\r\n",
    );
  });
  proxy.on("error", () => socket.destroy());
  socket.on("error", () => proxy.destroy());
  proxy.end();
});
const certificate = load("Iris.cer");
const download = httpServer((req, res) => {
  if (
    !allowed.check(req.socket.remoteAddress) ||
    req.headers.host !== ip + ":8081" ||
    req.method !== "GET" ||
    req.url !== "/Iris.cer"
  )
    return res.writeHead(404).end();
  res.writeHead(200, {
    "content-type": "application/x-x509-ca-cert",
    "cache-control": "no-store",
    "content-length": certificate.length,
  });
  res.end(certificate);
});
download.listen(8081, ip);
site.listen(8443, ip, () => console.log("https://" + host));
