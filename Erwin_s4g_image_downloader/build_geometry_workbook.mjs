import fs from "node:fs/promises";
import path from "node:path";
import { Workbook, SpreadsheetFile } from "@oai/artifact-tool";

const [directory, staging] = process.argv.slice(2);
const rows = JSON.parse(await fs.readFile(path.join(directory, "geometry_results.json"), "utf8"));
if (rows.length !== 182 || new Set(rows.map(row => row.name)).size !== 182) {
  throw new Error("Expected the 182 distinct galaxies in the paper sample.");
}
const workbook = Workbook.create();
const comparison = workbook.worksheets.add("Geometry comparison");
const reference = workbook.worksheets.add("Reference inputs");
const diagnostics = workbook.worksheets.add("Fit diagnostics");
const methods = workbook.worksheets.add("Methods and sources");
const last = rows.length + 6;
const links = {};

function columnName(number) {
  let label = "";
  while (number > 0) {
    number--;
    label = String.fromCharCode(65 + number % 26) + label;
    number = Math.floor(number / 26);
  }
  return label;
}

function base(sheet, title, lastColumn, endRow) {
  sheet.showGridLines = false;
  sheet.getRange(`B2:${lastColumn}${endRow}`).format.font = {
    name: "Helvetica Neue", size: 10, color: "#233B50",
  };
  sheet.getRange(`B2:${lastColumn}${endRow}`).format.verticalAlignment = "center";
  sheet.getRange("A:A").format.columnWidth = 2.83203125;
  sheet.getRange("B2").values = [[title]];
  sheet.getRange("B2").format.font = { name: "Helvetica Neue", size: 14, bold: true };
  sheet.getRange("B2").format.rowHeight = 22;
  sheet.getRange(`B2:${lastColumn}2`).format.borders = {
    bottom: { style: "thin", color: "#9DB3C1" },
  };
  sheet.getRange("B3").values = [[sheet.name]];
}

function dataSheet(sheet, title, note, columns, tableName) {
  const end = columnName(columns.length + 1);
  base(sheet, title, end, last);
  sheet.getRange("B5").values = [[note]];
  sheet.getRange(`B6:${end}6`).values = [columns.map(({ header }) => header)];
  sheet.getRange(`B7:${end}${last}`).values = rows.map(row =>
    columns.map(({ key }) => typeof key === "function" ? key(row) : (row[key] ?? null)));
  const table = sheet.tables.add(`B6:${end}${last}`, true, tableName);
  table.style = "TableStyleLight9";
  table.showFilterButton = true;
  const header = sheet.getRange(`B6:${end}6`);
  header.format.fill = "#E4EDF2";
  header.format.font = { name: "Helvetica Neue", size: 10, bold: true, color: "#233B50" };
  header.format.wrapText = true;
  header.format.horizontalAlignment = "center";
  header.format.rowHeight = 37;
  sheet.getRange(`B7:${end}${last}`).format.rowHeight = 14;
  for (const [index, column] of columns.entries()) {
    const letter = columnName(index + 2);
    sheet.getRange(`${letter}:${letter}`).format.columnWidth = column.width;
    if (column.format) {
      const range = sheet.getRange(`${letter}7:${letter}${last}`);
      range.setNumberFormat(column.format);
      range.format.horizontalAlignment = "right";
    }
    if (column.key === "flags") {
      sheet.getRange(`${letter}7:${letter}${last}`).format.wrapText = true;
      for (const [offset, row] of rows.entries()) {
        const length = row.flags.length;
        if (length > 98) sheet.getRange(`${letter}${offset + 7}`).format.rowHeight = length > 195 ? 42 : 28;
      }
    }
  }
}

const col = (header, key, width = 15, format = null) => ({ header, key, width, format });
const num = (header, key, width = 15) => col(header, key, width, "0.0");
const px = (header, key) => col(header, key, 14, "0.00");
const integer = (header, key, width = 12) => col(header, key, width, "0");
const labels = [col("Galaxy", "name", 17), integer("Paper ID", "id", 11)];

dataSheet(comparison, "Spitzer geometry by galaxy",
  "Green shows the reference geometry. Red shows provisional Photutils fits. See Reference inputs for the source of each metric.",
  [...labels, col("Overlay", () => "Open PNG", 14),
    num("Reference disc PA (°)", "ref_disc"), num("Photutils disc PA (°)", "fit_disc"),
    num("Disc PA change (°)", "disc_delta"), num("Reference bar PA (°)", "ref_bar"),
    num("Photutils bar PA (°)", "fit_bar"), num("Bar PA change (°)", "bar_delta"),
    num("Reference bar radius (″)", "ref_radius"), num("Photutils ellipticity peak radius (″)", "fit_radius", 20),
    px("Reference centre x (px)", "ref_x"), px("Photutils centre x (px)", "fit_x"),
    px("Reference centre y (px)", "ref_y"), px("Photutils centre y (px)", "fit_y"),
    px("Centre offset (px)", "centre_offset"),
    num("Salo inclination from axis ratio (°)", row => row.cat_eps == null ? null :
      Math.acos(Math.min(1, Math.max(0, 1 - row.cat_eps))) * 180 / Math.PI, 19),
    num("Photutils inclination (°)", "fit_inc", 17),
    num("Catalogue ellipticity peak radius (″)", "cat_peak", 20),
    num("Ellipticity peak radius change (″)", row => row.fit_radius == null || row.cat_peak == null ?
      null : row.fit_radius - row.cat_peak, 20), col("Review flags", "flags", 79)],
  "GeometryComparison");
links[1] = rows.map((row, i) => [`D${i + 7}`, `PNG/${row.name}.png`]);
comparison.getRange(`D7:D${last}`).format.font = { color: "#235F88", underline: "single" };

dataSheet(reference, "Reference geometry and provenance",
  "Catalogue values are used where an adopted paper value could not be verified. The figure centre stays in its original image frame.",
  [...labels, num("Reference disc PA (°)", "ref_disc"), col("Disc PA source", "disc_source", 22),
    num("Reference bar PA (°)", "ref_bar"), col("Bar PA source", "bar_source", 27),
    num("Reference visual bar radius (″)", "ref_radius", 19), col("Bar radius source", "radius_source", 28),
    px("Reference centre x (px)", "ref_x"), px("Reference centre y (px)", "ref_y"),
    col("Centre source", "centre_source", 22), num("Salo disc PA (°)", "cat_disc"),
    num("Herrera-Endoqui bar PA (°)", "cat_bar", 19),
    num("Herrera-Endoqui visual radius (″)", "cat_radius", 21),
    num("Herrera-Endoqui ellipticity peak radius (″)", "cat_peak", 23),
    col("Salo disc ellipticity", "cat_eps", 16, "0.000"),
    num("GitHub table inclination (°)", "cat_inc", 19),
    num("Paper figure inclination (°)", "ref_inc", 19),
    px("Figure FITS centre x (px)", "fig_x"), px("Figure FITS centre y (px)", "fig_y")],
  "ReferenceInputs");

dataSheet(diagnostics, "Photutils fit diagnostics",
  "Ranges are observed semimajor axes. Counts refer to the isophotes used for each reported measurement.",
  [...labels, num("Bar min (″)", "bar_min"), num("Bar max (″)", "bar_max"),
    num("Disc min (″)", "disc_min"), num("Disc max (″)", "disc_max"),
    integer("Bar isophotes", "n_bar"), integer("Disc isophotes", "n_disc"),
    integer("Centre isophotes", "n_centre"), num("Max disc PA deviation (°)", "disc_spread", 19),
    col("Review flags", "flags", 88)],
  "FitDiagnostics");

const sourceRows = [
  ["Row coverage", `All 182 entries in paper ID order. Photutils returned ${rows.filter(r => r.fit_disc != null).length} disc PAs, ${rows.filter(r => r.fit_bar != null).length} bar PAs, ${rows.filter(r => r.fit_radius != null).length} peak radii and ${rows.filter(r => r.fit_x != null).length} centres.`],
  ["Paper overrides", "The paper reports 26 revised bar PAs and 35 revised centres. The public material gives selected example values and the IC 796 disc PA of 144°. Full object-by-object corrections remain unverified."],
  ["Reference centre", "Salo xc and yc in 1-based S4G pixels. NGC 3185’s Salo centre (1162.07, 429.32) is outside the local image and the overlay uses FITS CRPIX. Figure centres retain their original frame."],
  ["Reference disc", "Salo outer-isophote PA and ellipticity, with documented paper PAs where available. The comparison inclination is acos(1 − ellipticity), using a thin circular disc. The GitHub table supplies a separate Muñoz-Mateos inclination."],
  ["Reference bar", "The projected visual semimajor axis is the centre-to-end distance. The Herrera-Endoqui ellipticity-peak radius is also retained as a separate comparator."],
  ["Photutils centre", "Median x and y of at least three accepted free-centre inner isophotes between max(2 px, 0.10 bar radii) and 0.50 bar radii."],
  ["Photutils bar PA", "Axial mean over accepted elongated isophotes from 0.45 to 0.85 reference bar radii. The reference geometry initializes the fit but PA, ellipticity and centre are free."],
  ["Photutils bar radius", "An interior ellipticity maximum within 0.35–1.35 reference bar radii. This is an ellipse-based proxy. Blank means that the fit did not bracket an interior maximum."],
  ["Photutils disc", "Axial mean PA and median axis ratio over the Salo radial interval if it begins at or beyond 1.15 bar radii. Salo’s Rmin and Rmax are in arcsec. Otherwise uses a flagged trial interval of 1.5–2.5 bar radii."],
  ["Fit quality", "Finite pixels with sigma clipping. Sparse PA intervals were retried at seven targeted radii and flagged where used. At least three qualifying ellipses are needed for interval summaries. Foreground masks were not reviewed."],
  ["Coordinate convention", "PA is east of north modulo 180°. Changes are signed, shortest axial differences (Photutils minus reference). The linear celestial WCS is used. Rows flag omitted SIP terms."],
  ["PNG key", "Green is the reference and red is Photutils. Cross marks the centre. Solid line spans the bar, dotted line shows PA only and dashed ellipse shows the disc. If a fit centre is unavailable, the red overlay uses the catalogue centre."],
  ["Erwin et al. (2023)", "Section 2.2, adopted geometry sources and corrections."],
  ["Erwin public figure notebook", "Figure-specific PAs, radii and centres in the notebook image frames."],
  ["Erwin scrambled map", "Galaxy IDs and sample membership."],
  ["Erwin bar table", "Inclination column credited to Muñoz-Mateos et al."],
  ["Salo et al. (2015)", "VizieR galaxy table xc, yc, PA, ell, Rmin and Rmax."],
  ["Herrera-Endoqui et al. (2015)", "VizieR Table 2 visual PA and sma, with smaEll as the ellipticity-peak radius."],
  ["Photutils", "Isophotal fitting with Ellipse and EllipseGeometry."],
];
base(methods, "Spitzer geometry comparison", "C", 5 + sourceRows.length);
methods.getRange("B:B").format.columnWidth = 32;
methods.getRange("C:C").format.columnWidth = 100;
methods.getRange("B5:C5").values = [["Item", "Definition or source"]];
methods.getRange("B5:C5").format.fill = "#E4EDF2";
methods.getRange("B5:C5").format.font = { bold: true };
methods.getRangeByIndexes(5, 1, sourceRows.length, 2).values = sourceRows;
const notes = methods.getRange(`C6:C${5 + sourceRows.length}`);
notes.format.wrapText = true;
notes.format.rowHeight = 30;
links[4] = [
  "https://arxiv.org/html/2306.15739#S2.SS2",
  "https://github.com/perwin/barprofiles_paper/blob/a7cd6f5ff0252b27c2d6ef69ef0aaef023bd8c68/barprofiles_figures_for_paper.ipynb",
  "https://github.com/perwin/barprofiles_paper/blob/main/data/scrambled_map.txt",
  "https://github.com/perwin/barprofiles_paper/blob/main/data/s4gbars_table.dat",
  "https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=J/ApJS/219/4/galaxies",
  "https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=J%2FA%2BA%2F582%2FA86%2Ftable2",
  "https://photutils.readthedocs.io/en/stable/user_guide/isophote.html",
].map((url, i) => [`B${18 + i}`, url]);
methods.getRange("B18:B24").format.font = { color: "#235F88", underline: "single" };

workbook.recalculate();
for (const [sheetName, range] of [[methods.name, "A1:C24"], [comparison.name, "A1:K13"],
  [reference.name, "A1:L13"], [diagnostics.name, "A1:L13"]]) {
  const preview = await workbook.render({ sheetName, range, scale: 1, format: "png" });
  await fs.writeFile(path.join(staging, `${sheetName}.png`), new Uint8Array(await preview.arrayBuffer()));
}
console.log((await workbook.inspect({
  kind: "table", range: "Geometry comparison!B6:K9", include: "values",
  tableMaxRows: 4, tableMaxCols: 10,
})).ndjson);
const result = await SpreadsheetFile.exportXlsx(workbook);
await result.save(path.join(staging, "geometry_draft.xlsx"));
await fs.writeFile(path.join(staging, "links.json"), JSON.stringify(links));
