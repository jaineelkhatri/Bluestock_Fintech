import fs from "node:fs/promises";
import path from "node:path";
import { createRequire } from "node:module";
import { pathToFileURL } from "node:url";
const [packages, input, output, previewPath] = process.argv.slice(2);
const require = createRequire(path.join(path.resolve(packages), "loader.cjs"));
const { Workbook, SpreadsheetFile } = await import(pathToFileURL(require.resolve("@oai/artifact-tool")).href);
const { sheets } = JSON.parse(await fs.readFile(input, "utf8"));
const workbook = Workbook.create();
for (const {name, columns, rows} of sheets) {
  const sheet = workbook.worksheets.add(name);
  sheet.showGridLines = false;
  const area = sheet.getRangeByIndexes(3, 0, rows.length+1, columns.length);
  area.values = [columns, ...rows];
  area.format.font = { name: "Helvetica Neue", size: 10 };
  sheet.getRange("A2").values = [[name]];
  sheet.getRange("A2").format.font = { name: "Helvetica Neue", size: 14, bold: true };
  sheet.getRange("A3").values = [[name === "Cash Flow Intelligence"
      ? "Latest available cash-flow observation per company · blank values indicate missing inputs"
      : "Latest recorded pattern · eight sign combinations plus unavailable or zero data"]];
  const headers = sheet.getRangeByIndexes(3, 0, 1, columns.length);
  headers.format = { fill: "#17344B", font: { name: "Helvetica Neue", color: "#FFFFFF", bold: true } };
  columns.forEach((name, index) => {
    const labelWidth = name === "cfo_quality_label" || name === "capital_allocation_label" ? 33 : 0;
    sheet.getCell(3,index).format.columnWidth = Math.max(15,name.length+2,labelWidth);
  });
  if (columns.length > 2) {
    const end = 4 + rows.length;
    for (const col of ["C","E","G","H"]) sheet.getRange(col+"5:"+col+end).setNumberFormat("#,##0.00");
  }
  sheet.freezePanes.freezeRows(4);
}
workbook.recalculate();
const preview = await workbook.render({sheetName: sheets[0].name, range: "A2:K12", format: "png"});
await fs.writeFile(previewPath, new Uint8Array(await preview.arrayBuffer()));
await (await SpreadsheetFile.exportXlsx(workbook)).save(output);
