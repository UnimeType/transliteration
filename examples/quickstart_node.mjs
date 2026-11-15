#!/usr/bin/env node
/**
 * Minimal zero-dependency Node.js 20+ example for `unimetype-convert-short-v3`.
 *
 * Usage:
 *   UNIMETYPE_LOCAL_URL=http://127.0.0.1:11434/v1 node examples/quickstart_node.mjs
 */

const BASE_URL = (process.env.UNIMETYPE_LOCAL_URL || "http://127.0.0.1:1234/v1").replace(/\/$/, "");
const API_KEY = process.env.UNIMETYPE_API_KEY || process.env.LM_API_TOKEN || "local";
const MODEL = process.env.UNIMETYPE_MODEL || "transliteration-2.0-4b";

function buildShortProtocolMessage({
  input,
  primaryLanguage = "chinese",
  enabledLanguages = [],
  operation = "convert",
  japaneseOutputStyle = "natural",
  rejectedOutputs = [],
  lexiconEntries = [],
}) {
  const langs = Array.from(new Set(["english", primaryLanguage, ...enabledLanguages])).sort();
  const payload = {
    operation,
    input,
    enabled_languages: langs,
    primary_language: primaryLanguage,
  };
  if (langs.includes("japanese")) {
    payload.japanese_output_style = japaneseOutputStyle;
  }
  if (operation === "reconvert" && rejectedOutputs.length > 0) {
    payload.rejected_outputs = rejectedOutputs;
  }
  if (lexiconEntries.length > 0) {
    payload.lexicon = { entries: lexiconEntries };
  }
  return JSON.stringify(payload).replace(/</g, "\\u003c");
}

async function convertText(params) {
  const wireMessage = buildShortProtocolMessage(params);
  const t0 = performance.now();
  const resp = await fetch(`${BASE_URL}/chat/completions`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${API_KEY}`,
    },
    body: JSON.stringify({
      model: MODEL,
      temperature: 0,
      max_tokens: 256,
      messages: [{ role: "user", content: wireMessage }],
    }),
  });
  if (!resp.ok) {
    throw new Error(`HTTP ${resp.status}: ${await resp.text()}`);
  }
  const data = await resp.json();
  const raw = data?.choices?.[0]?.message?.content ?? "";
  const cleaned = raw
    .replace(/^\s*<think>[\s\S]*?<\/think>\s*/, "")
    .split("<|im_end|>")[0]
    .split("<|endoftext|>")[0]
    .trim();
  return {
    output: cleaned,
    exhausted: cleaned === "UNIMETYPE_NO_ALTERNATIVE",
    elapsedMs: Math.round(performance.now() - t0),
  };
}

const sample = await convertText({
  input: "wo zai Overleaf li ba Table 3 de ablation jieguo bu shang le, shunbian jia le \\cite{vaswani2017}",
  primaryLanguage: "chinese",
});
console.log(`[${sample.elapsedMs} ms] ${sample.output}`);
