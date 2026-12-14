"use strict";
const list = document.getElementById("week-list");
const detail = document.getElementById("detail");
const search = document.getElementById("search");
const error = document.getElementById("error");
let weeks = [];
let selected = 1;
function text(tag, value, className) {
  const node = document.createElement(tag);
  node.textContent = value;
  if (className) node.className = className;
  return node;
}
function renderList() {
  list.replaceChildren();
  const term = search.value.trim().toLocaleLowerCase();
  const shown = weeks.filter(w => `${w.number} ${w.title} ${w.plan}`.toLocaleLowerCase().includes(term));
  if (!shown.length) list.append(text("p", "검색 결과가 없습니다.", "hint"));
  for (const week of shown) {
    const button = document.createElement("button");
    button.className = `week-button${week.number === selected ? " active" : ""}`;
    button.type = "button";
    button.setAttribute("aria-pressed", String(week.number === selected));
    button.append(text("strong", `${String(week.number).padStart(2, "0")}주`), text("span", week.title));
    button.addEventListener("click", () => { selected = week.number; renderList(); renderDetail(); });
    list.append(button);
  }
}
function renderDetail() {
  const week = weeks.find(w => w.number === selected);
  if (!week) return;
  detail.replaceChildren(text("div", `${week.number}주차${week.exam ? " · 평가" : " · 강의"}`, "detail-label"), text("h3", week.title));
  const plan = document.createElement("details");
  plan.open = true;
  const content = document.createElement("div");
  content.className = "plan";
  content.innerHTML = week.planHtml;
  plan.append(text("summary", "수업 계획"), content);
  detail.append(plan);
  if (week.slides.length) {
    const section = document.createElement("section"); section.className = "slides";
    section.append(text("h4", "슬라이드 원고"), text("p", "표지를 제외한 49장의 내용을 볼 수 있습니다. 원고는 저장소 자료를 기준으로 하며 최신 발표자료와 다를 수 있습니다.", "hint"));
    week.slides.forEach(([title, body], index) => {
      const row = document.createElement("details");
      row.append(text("summary", `${String(index + 2).padStart(2, "0")}  ${title}`), text("pre", body, "slide-body"));
      section.append(row);
    });
    detail.append(section);
  } else detail.append(text("p", "평가 주차입니다. 수업 계획을 확인하세요.", "hint"));
}
search.addEventListener("input", renderList);
fetch("course.json").then(response => { if (!response.ok) throw new Error("자료를 불러올 수 없습니다."); return response.json(); }).then(data => { weeks = data; renderList(); renderDetail(); }).catch(() => { detail.replaceChildren(); error.hidden = false; error.textContent = "강의 자료를 불러오지 못했습니다. 사이트 주소에서 다시 열어 주세요."; });
