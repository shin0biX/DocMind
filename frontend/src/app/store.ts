import { create } from 'zustand';

interface State {
  activeDocumentId: string | null;
  setActiveDocument: (id: string | null) => void;
  costToday: number;
  setCostToday: (v: number) => void;
}

export const useAppStore = create<State>((set) => ({
  activeDocumentId: null,
  setActiveDocument: (id) => set({ activeDocumentId: id }),
  costToday: 0,
  setCostToday: (v) => set({ costToday: v }),
}));