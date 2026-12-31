import { create } from "zustand";

export interface UserProfile {
  id: string;
  name: string;
  email: string;
  avatarUrl?: string;
}

type AuthenticationStatus =
  | "unauthenticated"
  | "authenticated";

interface UserState {
  user: UserProfile | null;
  status: AuthenticationStatus;

  setUser: (user: UserProfile) => void;
  clearUser: () => void;
}

export const useUserStore = create<UserState>()((set) => ({
  user: null,
  status: "unauthenticated",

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
}));
