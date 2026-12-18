import { create } from "zustand";
export const useCameraStore = create((set) => ({
  device: localStorage.getItem("iris-camera") || "",
  setDevice: (device) => {
    localStorage.setItem("iris-camera", device);
    set({ device });
  },
}));
