export class InvalidReportNameError extends Error {
  constructor(name: string) {
    super(`invalid report name: ${JSON.stringify(name)}`);
    this.name = 'InvalidReportNameError';
  }
}
