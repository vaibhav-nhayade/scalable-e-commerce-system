import { create } from "zustand";
import type { AuthUser } from "@/types/auth";

export type UserProfile = AuthUser;

export type AuthenticationStatus =
  | "checking"
  | "unauthenticated"
  | "authenticated";

interface UserState {
  user: UserProfile | null;
  status: AuthenticationStatus;

  setUser: (user: UserProfile) => void;
  clearUser: () => void;
  setChecking: () => void;
}

export const useUserStore = create<UserState>()((set) => ({
  user: null,
  status: "checking",

  setUser: (user) => {
    set({
      user,
      status: "authenticated",
    });
  },

  clearUser: () => {
    set({
      user: null,
      status: "unauthenticated",
    });
  },

  setChecking: () => {
    set({
      user: null,
      status: "checking",
    });
  },
}));
