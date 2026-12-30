export type DayNumbers = { day: string; answered: number; refused: number; typical_seconds: number | null };

export type Analytics = {
  questions: number;
  answered: number;
  people: number;
  typical_seconds: number | null;
  good: number;
  bad: number;
  days: DayNumbers[];
  documents: { ready: number; waiting: number; failed: number };
};
