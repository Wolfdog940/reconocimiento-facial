import { reason } from "../../../components/Notice/reason";
import Panel from "../../../components/Panel/Panel";
import Notice from "../../../components/Notice/Notice";
import SearchPeople from "../SearchPeople/SearchPeople";
import PeopleList from "../PeopleList/PeopleList";
import { useState, useEffect } from "react";

import { list } from "../../services/people";

import Edit from "../Edit/Edit";
import ResetExpressions from "../ResetExpressions/ResetExpressions";
import "../../styles/people.css";
export default function Directory() {
  const [q, query] = useState(""),
    [page, setPage] = useState(1),
    [version, reload] = useState(0);
  const [data, setData] = useState(null),
    [error, setError] = useState(""),
    [selected, select] = useState(null);
  useEffect(() => {
    const ctrl = new AbortController();
    setError("");
    setData(null);
    const timer = setTimeout(
      () =>
        list(q, page, ctrl.signal)
          .then((result) => {
            if (!ctrl.signal.aborted) setData(result);
          })
          .catch((e) => {
            if (!ctrl.signal.aborted) setError(reason(e));
          }),
      150,
    );
    return () => {
      clearTimeout(timer);
      ctrl.abort();
    };
  }, [q, page, version]);
  function changed() {
    select(null);
    reload((n) => n + 1);
    setPage(1);
  }

  return (
    <Panel className="directory">
      <SearchPeople
        q={q}
        change={(value) => {
          query(value);
          setPage(1);
        }}
      />
      {error ? (
        <Notice error={error} retry={changed} />
      ) : (
        <PeopleList
          data={data}
          q={q}
          page={page}
          setPage={setPage}
          select={select}
        />
      )}
      {selected?.resetting ? (
        <ResetExpressions
          person={selected.person}
          close={() => select(null)}
          changed={() => {
            select(null);
            reload((n) => n + 1);
          }}
        />
      ) : (
        selected && (
          <Edit {...selected} close={() => select(null)} changed={changed} />
        )
      )}
    </Panel>
  );
}
