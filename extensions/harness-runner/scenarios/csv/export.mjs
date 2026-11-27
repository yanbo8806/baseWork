/** Export fictional customer records to a CSV suitable for spreadsheet viewing. */
export function exportCustomers(rows) {
  return '客户名称,联系人,备注\r\n' + rows.map(row => [row.name, row.contact, row.note].join(',')).join('\r\n')
}
