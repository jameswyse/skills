export function createAuditLog() {
  return [];
}

export function recordExport(auditLog, entry) {
  auditLog.push(entry);
}
