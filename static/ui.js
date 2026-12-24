const $ = (id) => document.getElementById(id),
  esc = (x) =>
    String(x)
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;");
const num = (n, k = 2) =>
    n.toLocaleString("fr-FR", {
      minimumFractionDigits: k,
      maximumFractionDigits: k,
    }),
  amp = (n) => num(n) + " A";
let study,
  request,
  decisions,
  panel = 0,
  view = "overview",
  selected = 0,
  demo;
async function post(path, payload) {
  const res = await fetch(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const msg = (await res.json()).detail;
    throw Error(
      typeof msg === "string" ? msg : "Données invalides ou trop volumineuses.",
    );
  }
  return res;
}
async function analyse(text, voltage) {
  const req = { text, voltage };
  const output = await (await post("/analyse", req)).json();
  request = req;
  study = output;
  panel = selected = 0;
  view = "overview";
  decisions = output.rows.map(() => "");
  const initial = text.trim() === demo.trim() && voltage === 230;
  $("source").textContent = initial ? "ÉTUDE DE DÉMONSTRATION" : "ÉTUDE LOCALE";
  $("name").textContent = initial
    ? "Bâtiment tertiaire · Rabat"
    : "Projet importé · CFO / CFA";
  $("alert").textContent = "";
  render();
}
const ptag = (x) => '<span class="pill">' + esc(x) + "</span>";
function overview() {
  const p = study.panels[panel],
    rows = study.rows.filter((r) => r.tableau === p.name);
  const a = Math.max(...p.before),
    b = Math.max(...p.after);
  return `<div class="row"><label>Tableau &nbsp;<select id="panel">${study.panels.map((x, i) => `<option value="${i}" ${i === panel ? "selected" : ""}>${esc(x.name)}</option>`).join("")}</select></label><small>${rows.length} départs · ${study.voltage} V simples</small><span class="grow"></span>${ptag(p.status)}</div>
 <div class="cards">${[
   ["Puissance demandée", num(p.watts / 1000, 3) + " kW"],
   ["Pic actuel", amp(a)],
   ["Pic proposé", amp(b)],
   ["Réduction du pic", num(Math.max(0, (100 * (a - b)) / a), 1) + " %"],
 ]
   .map(([x, y]) => `<section>${x}<strong>${y}</strong></section>`)
   .join("")}</div>
 <div class="columns"><section><div class="row"><h2 class="grow">Courant par phase</h2><span class="legend"> Actuel</span><span class="legend"> Proposé</span></div>
 ${p.before.map((v, k) => `<div class="bars"><b>L${k + 1}</b><div>${[v, p.after[k]].map((t) => `<div class="track"><i style="--v:${(t / a) * 72}%"></i>${amp(t)}</div>`).join("")}</div></div>`).join("")}
 <p><small>Somme des modules par phase · hypothèse de charges simultanées après application de k.</small></p></section>
 <section class="moves"><h2>Réaffectations · ${p.changes}</h2>${
   rows
     .filter((r) => r.proposal !== r.phase)
     .map(
       (r) =>
         `<div class="move"><span>${esc(r.circuit)}</span><div class="grow">${esc(r.designation)}</div>${r.phase} → <b class="good">${r.proposal}</b></div>`,
     )
     .join("") || "<p>Aucun changement proposé.</p>"
 }<p><small>Les départs fixes et triphasés sont conservés.</small></p><button data-view="review">Revoir les familles →</button></section></div>
 <section><div class="row"><h2 class="grow">Carnet des départs</h2><button data-view="learn">Comprendre le calcul</button></div><div class="scroll"><table><thead><tr>${["Repère", "Désignation", "P demandée", "FP", "I / phase", "Actuel", "Proposé", "Mobilité"].map((x) => "<th>" + x + "</th>").join("")}</tr></thead><tbody>${rows.map((r) => `<tr><td>${esc(r.circuit)}</td><td>${esc(r.designation)}</td><td>${num(r.watts, 1)} W</td><td>${num(r.fp)}</td><td>${amp(r.amp)}</td><td>${r.phase}</td><td>${r.phase === r.proposal ? r.phase : ptag(r.proposal)}</td><td>${r.mobile === "oui" ? "Libre" : "Fixe"}</td></tr>`).join("")}</tbody></table></div></section>`;
}
function review() {
  return `<section><h2>Classification assistée · tous les tableaux</h2><p>Le modèle local compare les libellés à 60 exemples fictifs. Le score sur 100 est indicatif, sans calibration. Choisis une famille pour chaque ligne. Les choix ne modifient pas le calcul.</p>
 <div class="scroll"><table><thead><tr><th>Départ</th><th>Libellé</th><th>Proposition IA</th><th>Score</th><th>Décision humaine</th></tr></thead><tbody>
 ${study.rows.map((r, i) => `<tr><td>${esc(r.tableau)} / ${esc(r.circuit)}</td><td>${esc(r.designation)}</td><td>${r.suggestion ? ptag(r.suggestion) + "<small>Voisin · " + esc(r.example) + "</small>" : '<span class="pill warn">Abstention</span>'}</td><td>${r.score}</td><td><select aria-label="Famille ligne ${i + 1}" data-index="${i}"><option value="">À vérifier</option>${study.families.map((x) => `<option ${decisions[i] === x ? "selected" : ""}>${esc(x)}</option>`).join("")}</select></td></tr>`).join("")}</tbody></table></div></section>`;
}
function learn() {
  const r = study.rows[selected],
    ph = r.phase === "3P" ? 3 : 1;
  return `<section class="prose"><div class="eyebrow">PYVOLT ACADEMY · MISSION DE CALCUL</div><h2>Quel courant ce départ appelle-t-il par phase ?</h2>
 <label>Choisis ton départ &nbsp;<select id="lesson">${study.rows.map((x, i) => `<option value="${i}" ${selected === i ? "selected" : ""}>${esc(x.tableau + " / " + x.circuit + " · " + x.designation)}</option>`).join("")}</select></label>
 <p>${r.quantite} appareil(s) de ${r.puissance_W} W absorbés chacun · k = ${r.k} · FP = ${r.fp} · ${study.voltage} V simples · ${ph === 1 ? "monophasé" : "triphasé équilibré"}.</p>
 <p>Commence par estimer la puissance active demandée. Comment la répartir entre les phases ?</p>
 <form id="quiz" class="row"><label>Ta prédiction en A <input id="guess" type="number" min="0" step="any" required></label><button class="cta">Vérifier</button></form>
 <p id="answer"></p><details><summary>Indice</summary><p>Multiplie la puissance unitaire par la quantité et k. Divise ensuite la puissance par le nombre de phases, la tension simple et le facteur de puissance.</p></details><div id="explain"></div></section>`;
}
function method() {
  return `<section class="prose"><h2>Trois décisions distinctes</h2>
<h3>1 · Identifier les usages</h3><p>Une régression logistique apprend les fragments de 3 à 5 caractères des libellés pondérés par TF-IDF. Si le score maximal est inférieur à 55 %, l’écart aux deux premiers inférieur à 18 points ou la similarité au voisin inférieure à 0,31, l’IA s’abstient. Seuils expérimentaux. Vérifie toutes les propositions.</p>
<h3>2 · Calculer la charge</h3><p>P = quantité × puissance unitaire absorbée × k. I = P / (nombre de phases × U simple × FP). Pour 3P équilibré, 3 U simple = √3 U composée. Les courants sont additionnés en module. Un FP plus faible augmente le courant à puissance active constante. Les alimentations CFA sont comptées côté secteur, hors doubles comptes PoE.</p>
<h3>3 · Réduire le pic</h3><p>Le solveur HiGHS affecte chaque départ mobile à une seule phase. Il minimise le courant maximal estimé puis les déplacements. Il ne modélise ni les harmoniques, ni le neutre partagé, ni les liaisons de protection. Verrouille les circuits contraints. Une baisse du pic ne prouve aucune économie d’énergie.</p>
<p>Vérifier le régime de neutre, les contraintes de sécurité, les données constructeur et les exigences marocaines applicables. Aucun dimensionnement certifié.</p><a href="https://www.electrical-installation.org/enwiki/Main_Page" target="_blank" rel="noreferrer">Guide de l’installation électrique</a> · <a href="https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.milp.html" target="_blank" rel="noreferrer">Méthode du solveur</a></section>`;
}
function count() {
  return decisions.filter((x) => !x).length;
}
function render() {
  $("pending").textContent = count();
  document
    .querySelectorAll("nav button")
    .forEach((b) => b.classList.toggle("active", b.dataset.view === view));
  $("view").innerHTML = { overview, review, learn, method }[view]();
  if ($("panel"))
    $("panel").onchange = (e) => {
      panel = +e.target.value;
      render();
    };
  if ($("lesson"))
    $("lesson").onchange = (e) => {
      selected = +e.target.value;
      render();
    };
  document.querySelectorAll("[data-index]").forEach(
    (el) =>
      (el.onchange = () => {
        decisions[el.dataset.index] = el.value;
        $("pending").textContent = count();
      }),
  );
  let attempts = 0;
  if ($("quiz"))
    $("quiz").onsubmit = (e) => {
      e.preventDefault();
      const r = study.rows[selected],
        ph = r.phase === "3P" ? 3 : 1,
        v = +$("guess").value,
        correct =
          Math.abs(v - r.amp) <= Math.max(0.005, Math.min(0.05, r.amp * 0.01));
      attempts++;
      $("answer").textContent = correct
        ? "Exact à la tolérance près. Explique maintenant le rôle de k."
        : Math.abs(v - r.amp * r.fp) < 0.01 && r.fp < 1
          ? "Vérifie le facteur de puissance."
          : ph === 3 && Math.abs(v - r.amp * 3) < 0.01
            ? "La puissance se répartit entre trois phases."
            : "Reprends la puissance demandée, puis vérifie tes unités.";
      if (correct || attempts >= 2)
        $("explain").innerHTML =
          `<pre>p = ${r.quantite} * ${r.puissance_W} * ${r.k}
i = p / (${ph} * ${study.voltage} * ${r.fp})
print(round(i, 3))</pre><p>${num(r.watts, 2)} W → ${num(r.amp, 3)} A par phase. Recommence avec un autre départ.</p>`;
    };
}
document.addEventListener("click", (e) => {
  const b = e.target.closest("[data-view]");
  if (study && b) {
    view = b.dataset.view;
    render();
  }
});
$("edit").onclick = $("open").onclick = () => {
  $("issues").textContent = "";
  $("csv").value = request?.text || demo || "";
  $("file").value = "";
  $("voltage").value = request?.voltage || 230;
  $("inputs").showModal();
};
$("file").onchange = async (e) => {
  const f = e.target.files[0];
  if (f) $("csv").value = await f.text();
};
$("close").onclick = () => $("inputs").close();
$("form").onsubmit = async (e) => {
  e.preventDefault();
  const b = e.submitter;
  b.disabled = true;
  try {
    await analyse($("csv").value, +$("voltage").value);
    $("inputs").close();
  } catch (err) {
    $("issues").textContent = err.message;
  } finally {
    b.disabled = false;
  }
};
$("download").onclick = () => {
  if (!study) return;
  $("status").textContent = count()
    ? count() + " familles restent à vérifier. Export en brouillon."
    : "Toutes les familles ont été renseignées.";
  $("approved").checked = false;
  $("approved").disabled = !!count();
  $("export").showModal();
};
$("cancel").onclick = () => $("export").close();
$("save").onclick = async () => {
  try {
    const res = await post("/export", {
      ...request,
      decisions,
      approved: $("approved").checked,
      proposals: study.rows.map((x) => x.proposal),
    });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(await res.blob());
    a.download = "VoltPlan.xlsx";
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 3000);
    $("export").close();
  } catch (e) {
    $("status").textContent = e.message;
  }
};
fetch("/demo.csv")
  .then((r) => r.text())
  .then((t) => {
    demo = t;
    return analyse(t, 230);
  })
  .catch((e) => ($("alert").textContent = e.message));
