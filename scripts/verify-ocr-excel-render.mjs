// QA-only inspection through the bundled spreadsheet runtime, never a production dependency.
import fs from 'node:fs/promises'
import path from 'node:path'
import { FileBlob, SpreadsheetFile } from '@oai/artifact-tool'

const [input, output] = process.argv.slice(2)
if (!input || !output) throw new Error('Usage: verify-ocr-excel-render.mjs <downloaded.xlsx> <qa-directory>')
await fs.mkdir(output, { recursive: true })
const workbook = await SpreadsheetFile.importXlsx(await FileBlob.load(input))
const summary = await workbook.inspect({ kind: 'sheet', include: 'id,name', maxChars: 3000 })
console.log(summary.ndjson)
// The workbook names are fixed by the application. Stop at the first absent table sheet.
const names = []
for (let index = 1; index <= 30; index++) {
  try { workbook.worksheets.getItem('表格' + index); names.push('表格' + index) } catch { break }
}
names.push('识别说明')
for (let index = 0; index < names.length; index++) {
  const name = names[index]
  const range = name === '识别说明' ? 'A1:B11' : 'A1:F9'
  const inspected = await workbook.inspect({ kind: 'table', range: name + '!' + range, include: 'values,formulas', tableMaxRows: 10, tableMaxCols: 6, maxChars: 5000 })
  await fs.writeFile(path.join(output, 'sheet-' + (index + 1) + '.jsonl'), inspected.ndjson)
  const preview = await workbook.render({ sheetName: name, range, scale: 1.6, format: 'png' })
  await fs.writeFile(path.join(output, 'sheet-' + (index + 1) + '.png'), new Uint8Array(await preview.arrayBuffer()))
  console.log('Rendered', name)
}
