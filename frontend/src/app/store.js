import { create } from 'zustand';
export const useAppStore = create((set) => ({
    activeDocumentId: null,
    setActiveDocument: (id) => set({ activeDocumentId: id }),
    costToday: 0,
    setCostToday: (v) => set({ costToday: v }),
}));
