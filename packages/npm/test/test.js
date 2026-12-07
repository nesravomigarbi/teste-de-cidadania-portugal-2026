import assert from "node:assert";
import { naturalisations, table, TABLES } from "../src/index.js";
assert.strictEqual(naturalisations({ ano: 2025, tipo: "total" }), 25829);
assert.strictEqual(naturalisations({ tipo: "casamento_uniao_facto" }).length, 18);
for (const t of TABLES) assert.ok(table(t).length > 0, t);
console.log("ok");
