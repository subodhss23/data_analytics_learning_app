import { loadPyodide } from "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.mjs";

let pyodide = null;

function status(value) {
  self.postMessage({ type: "status", status: value });
}

self.onmessage = async (event) => {
  const { id, type, files, code } = event.data;
  try {
    if (type === "init") {
      if (!pyodide) {
        status("booting");
        pyodide = await loadPyodide();
        status("loading");
        await pyodide.loadPackage(["pandas"]);
      }
      self.postMessage({ type: "ready", id });
      return;
    }

    if (!pyodide) throw new Error("Python is not ready yet.");

    if (type === "load") {
      status("loading");
      pyodide.FS.mkdirTree("/data");
      for (const [name, content] of Object.entries(files ?? {})) {
        pyodide.FS.writeFile(`/data/${name}`, content);
      }
      self.postMessage({ type: "loaded", id });
      return;
    }

    if (type === "run") {
      status("running");
      pyodide.runPython("result = None");
      await pyodide.runPythonAsync(code);
      const json = pyodide.runPython(`
import json
if result is None:
    raise ValueError("Assign your final DataFrame to result")
result.to_json(orient="split", date_format="iso")
`);
      const parsed = JSON.parse(json);
      const columns = parsed.columns ?? [];
      const rows = (parsed.data ?? []).map((row) =>
        Object.fromEntries(columns.map((column, index) => [column, row[index]])),
      );
      self.postMessage({
        type: "result",
        id,
        columns,
        rows,
        rowCount: rows.length,
      });
      return;
    }

    throw new Error(`Unknown worker request: ${type}`);
  } catch (error) {
    self.postMessage({
      type: "error",
      id,
      message: String(error?.message ?? error),
      traceback: String(error?.stack ?? ""),
    });
  }
};
