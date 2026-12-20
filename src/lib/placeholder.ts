/** Matches any [SQUARE BRACKET] token left in content.ts for the owner to fill. */
export const PLACEHOLDER = /\[[^\]]+\]/;

export const isPlaceholder = (value: string | null | undefined): boolean =>
  !value || PLACEHOLDER.test(value);
