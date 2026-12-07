export type Row = Record<string, string>;
export declare const HOMEPAGE: string;
export declare const TABLES: string[];
export declare function rawCsv(name: string): string;
export declare function table(name: string): Row[];
export declare function naturalisations(opts: { ano: number; tipo: string }): number | null;
export declare function naturalisations(opts?: { ano?: number; tipo?: string }): Row[];
