export const ErrorCode = Object.freeze({
  INVALID_QUANTITY: 'INVALID_QUANTITY',
  UNKNOWN_SKU: 'UNKNOWN_SKU',
  INSUFFICIENT_STOCK: 'INSUFFICIENT_STOCK',
  INSUFFICIENT_RESERVATION: 'INSUFFICIENT_RESERVATION',
} as const);

export type ErrorCode = (typeof ErrorCode)[keyof typeof ErrorCode];

export class InventoryError extends Error {
  code: ErrorCode;

  constructor(code: ErrorCode, message: string) {
    super(message);
    this.name = 'InventoryError';
    this.code = code;
  }
}
