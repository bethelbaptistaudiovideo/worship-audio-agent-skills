// Pass only the selected listening copies to the current Codex model.
import { readFile } from "node:fs/promises";
import { join, resolve } from "node:path";

export async function audition(repl, run, selection) {
  if (typeof repl.emitAudio !== "function") throw Error("Native audio unavailable");
  const dir = resolve(repl.cwd, run, "blind");
  const trial = JSON.parse(await readFile(join(dir, "manifest.json"), "utf8"));
  const available = [...(trial.reference ? ["Reference"] : []), ...trial.labels];
  const labels = selection ?? available;
  if (!labels.length || labels.some(label =>
    !/^(Reference|[A-H])$/.test(label) || !available.includes(label))) {
    throw Error("Select labels from the blind manifest");
  }
  repl.write({ trial: trial.run_id, aimpoint: trial.aimpoint, question: trial.question,
    hidden_repeat: trial.hidden_repeat ?? true });
  for (const label of labels) {
    const wav = await readFile(join(dir, label + ".wav"));
    if (wav.toString("ascii", 0, 4) !== "RIFF" || wav.toString("ascii", 8, 12) !== "WAVE")
      throw Error("Expected a WAV listening copy");
    repl.write(label);
    await repl.emitAudio("data:audio/wav;base64," + wav.toString("base64"));
  }
}
