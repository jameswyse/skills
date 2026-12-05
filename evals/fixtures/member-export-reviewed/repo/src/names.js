const CONTROL_CHARACTERS = /[\u0000-\u001f\u007f]/;

export function validateName(name) {
  const trimmed = name.trim();
  if (trimmed.length === 0 || trimmed.length > 80 || CONTROL_CHARACTERS.test(trimmed)) {
    return { ok: false, reason: "invalid-name" };
  }
  return { ok: true, name: trimmed };
}
