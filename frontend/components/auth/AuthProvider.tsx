"use client";

import {
    createContext,
    ReactNode,
    useContext,
    useEffect,
    useState,
} from "react";

import {
    getCurrentUser,
    logoutUser,
    UserResponse,
} from "@/lib/api";

type AuthContextValue ={
    user: UserResponse | null;
    loading: boolean;
    refreshUser: () => Promise<void>;
    logout: () => Promise<void>;
};

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({
    children,
}: {
    children: ReactNode;
}) {
    const [user, setUser] = useState<UserResponse | null>(null);
    const [loading, setLoading] = useState(true);

    async function refreshUser() {
        try {
            const currentUser = await getCurrentUser();
            setUser(currentUser);
        } catch {
            setUser(null);
        }
    }

    async function logout() {
        await logoutUser();
        setUser(null);
    }

    useEffect(() => {
        async function loadUser() {
            await refreshUser();
            setLoading(false);
        }

        void loadUser();
    }, []);

    return (
        <AuthContext.Provider
            value={{
                user,
                loading,
                refreshUser,
                logout,
            }}
        >
            {children}
        </AuthContext.Provider>
    );
}

export function useAuth() {
    const context = useContext(AuthContext);

    if (context == null) {
        throw new Error(
            "useAuth must be used within an AuthProvider.",
        );
    }

    return context;
}