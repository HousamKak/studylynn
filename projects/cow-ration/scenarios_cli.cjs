// Prints the three scenario rations for the default cow as [{feed: kgDM}, ...]. Used by build_xlsx.py.
const fs = require("fs"), path = require("path"), { execFileSync } = require("child_process");
const m = { exports: {} };
new Function("module", fs.readFileSync(path.join(__dirname, "engine.js"), "utf8"))(m);
const data = JSON.parse(execFileSync(process.argv[2] || "python", [path.join(__dirname, "dump_data.py")], { encoding: "utf8" }));
const D = m.exports.prepare(data);
console.log(JSON.stringify(m.exports.scenarios(D, D.DEFAULTS).map(s =>
  Object.fromEntries([].concat(s.input.forages, s.input.energy, s.input.protein)))));
