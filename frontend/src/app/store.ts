import { create } from 'zustand';
import { applyTheme, getStoredTheme, type ThemeMode } from '../lib/theme';

interface State {
  activeDocumentId: string | null;
  setActiveDocument: (id: string | null) => void;
  costToday: number;
  setCostToday: (v: number) => void;
  theme: ThemeMode;
  setTheme: (mode: ThemeMode) => void;
}

export const useAppStore = create<State>((set) => ({
  activeDocumentId: null,
  setActiveDocument: (id) => set({ activeDocumentId: id }),
  costToday: 0,
  setCostToday: (v) => set({ costToday: v }),
  theme: getStoredTheme(),
  setTheme: (mode) => {
    applyTheme(mode);
    set({ theme: mode });
  },
}));