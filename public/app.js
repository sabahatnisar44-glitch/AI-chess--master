const $ = id => document.getElementById(id);
const GLYPHS = {K:"♔",Q:"♕",R:"♖",B:"♗",N:"♘",P:"♙",k:"♚",q:"♛",r:"♜",b:"♝",n:"♞",p:"♟"};
const glyph = p => GLYPHS[p] + "\uFE0E"; // keep the pawn from turning into an emoji
let game = null, redo = [], selected = null, busy = false, epoch = 0, message = "";
const START_TEXT = $("assistant").textContent;

async function api(path, moves) {
  const res = await fetch("/api/" + path, {method: "POST", headers: {"Content-Type": "application/json"},
    body: JSON.stringify({moves, level: $("level").value})});
  if (!res.ok) throw new Error((await res.json().catch(() => ({}))).detail || "Server error " + res.status);
  return res.json();
}

// Runs one request; a reply that arrives after New game is discarded.
async function run(path, moves, done) {
  if (busy) return;
  const mine = epoch;
  busy = true; message = ""; render();
  try {
    const data = await api(path, moves);
    if (mine === epoch) done(data);
  } catch (e) {
    if (mine === epoch) message = e.message + ". Please try again.";
  }
  if (mine === epoch) { busy = false; render(); }
}

const update = data => { game = data; selected = null; if (data.stats) $("stats").textContent =
  `Last AI search: ${data.stats.nodes.toLocaleString()} nodes, ${data.stats.cutoffs.toLocaleString()} cutoffs`; };

function humanTurn() {
  const mode = $("mode").value;
  return mode === "Human vs Human" || (mode === "Human vs AI" && game.turn === $("human").value);
}

function click(sq) {
  const own = game.pieces[sq] && (game.pieces[sq] === game.pieces[sq].toUpperCase()) === (game.turn === "White");
  const options = selected ? game.legal.filter(m => m.startsWith(selected + sq)) : [];
  if (options.length) {
    const move = options.find(m => m[4] === $("promotion").value) || options[0];
    run("state", [...game.moves, move], d => { redo = []; update(d); });
  } else { selected = own ? sq : null; render(); }
}

function render() {
  if (!game) { $("status").textContent = message || "Loading…"; return; }
  const flip = $("mode").value === "Human vs AI" && $("human").value === "Black";
  const locked = busy || game.over || !humanTurn();
  const targets = selected ? game.legal.filter(m => m.startsWith(selected)).map(m => m.slice(2, 4)) : [];
  $("status").textContent = message || (busy ? "Thinking…" : game.status);
  $("board").replaceChildren(...Array.from({length: 64}, (_, i) => {
    const file = flip ? 7 - i % 8 : i % 8, rank = flip ? (i >> 3) + 1 : 8 - (i >> 3);
    const sq = "abcdefgh"[file] + rank, piece = game.pieces[sq], b = document.createElement("button");
    b.className = [(file + rank) % 2 === 0 ? "light" : "", piece && piece === piece.toLowerCase() ? "black" : "",
      sq === selected ? "selected" : targets.includes(sq) ? "target" : "", sq === game.check ? "check" : ""].join(" ");
    b.textContent = piece ? glyph(piece) : targets.includes(sq) ? "•" : "";
    b.dataset.sq = sq;
    b.setAttribute("aria-label", sq + (piece ? " " + (piece === piece.toUpperCase() ? "white " : "black ") + {k:"king",q:"queen",r:"rook",b:"bishop",n:"knight",p:"pawn"}[piece.toLowerCase()] : " empty"));
    b.disabled = locked; b.onclick = () => click(sq);
    return b;
  }));
  $("ai").hidden = humanTurn() || game.over;
  $("ai").textContent = $("mode").value === "AI vs AI" ? "▶ AI vs AI — next move" : "▶ Make AI move";
  $("ai").disabled = $("analyse").disabled = busy;
  $("undo").disabled = busy || !game.moves.length;
  $("redo").disabled = busy || !redo.length;
  $("capW").textContent = game.captured.white.map(glyph).join(" ") || "—";
  $("capB").textContent = game.captured.black.map(glyph).join(" ") || "—";
  const lines = [];
  for (let i = 0; i < game.history.length; i += 2) lines.push(`${i / 2 + 1}. ${game.history[i]} ${game.history[i + 1] || ""}`);
  $("history").textContent = lines.join("\n") || "No moves yet";
}

function reset() {
  epoch++; busy = false; redo = []; selected = null; game = null;
  $("stats").textContent = ""; $("assistant").textContent = START_TEXT;
  run("state", [], update);
}

$("new").onclick = $("restart").onclick = reset;
$("ai").onclick = () => run("ai", game.moves, d => { redo = []; update(d); });
$("analyse").onclick = () => run("analyse", game.moves, d => { $("assistant").textContent = d.text; });
$("undo").onclick = () => run("state", game.moves.slice(0, -1), d => { redo.push(game.moves.at(-1)); update(d); });
$("redo").onclick = () => run("state", [...game.moves, redo.at(-1)], d => { redo.pop(); update(d); });
for (const id of ["mode", "level", "human"]) $(id).onchange = () => { selected = null; render(); };
[...$("tabs").children].forEach((tab, n, all) => tab.onclick = () => {
  all.forEach((t, i) => t.setAttribute("aria-pressed", i === n));
  document.querySelectorAll(".panel").forEach((p, i) => p.hidden = i !== n);
});
reset();
