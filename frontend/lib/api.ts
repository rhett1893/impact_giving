const API_BASE_URL =
    process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export type UserResponse = {
    id: string;
    email: string;
    role: "user" | "admin";
    status: "active" | "suspended" | "deactivated";
};

export type RegisterRequest = {
    email: string;
    password: string;
};

export async function registerUser(
    data: RegisterRequest,
): Promise<UserResponse> {
    const response = await fetch(`${API_BASE_URL}/auth/register`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify(data)
    });

    if (!response.ok) {
        const body = await response.json().catch(() => null);
        throw new Error(
            body?.detail ?? "Unable to create account.",
        );
    }
    
    return response.json();
}

export type LoginRequest = {
    email: string;
    password: string;
};

export type TokenResponse = {
    access_token: string;
    token_type: "bearer";
};

// # version 1 - prior to cookies enabled
// export async function loginUser(
//     data: LoginRequest,
// ): Promise<TokenResponse> {
//     const response = await fetch(`${API_BASE_URL}/auth/login`, {
//         method: "POST",
//         headers: {
//             "Content-Type" : "application/json",
//         },
//         body: JSON.stringify(data),
//     });

//     if (!response.ok) {
//         const body = await response.json().catch(() => null);

//         throw new Error(
//             body?.detail ?? "Unable to log in.",
//         );
//     }

//     return response.json();
// }
export async function loginUser(
    data: LoginRequest,
): Promise<UserResponse> {
    const response = await fetch(`${API_BASE_URL}/auth/login`, {
        method: "POST",
        headers: {
            "Content-Type" : "application/json",
        },
        credentials: "include",
        body: JSON.stringify(data),
    });

    if (!response.ok) {
        const body = await response.json().catch(() => null);

        throw new Error(
            body?.detail ?? "Unable to log in.",
        );
    }

    return response.json();
}

export async function getCurrentUser(): Promise<UserResponse> {
    const response = await fetch(`${API_BASE_URL}/auth/me`, {
        credentials: "include",
    });

    if (!response.ok) {
        const body = await response.json().catch(() => null);

        throw new Error(
            body?.detail ?? "Unable to load current user.",
        );
    }

    return response.json();
}

export async function logoutUser(): Promise<void>{
    const response = await fetch(`${API_BASE_URL}/auth/logout`, {
        method : "POST",
        credentials : "include",
    });

    if (!response.ok){
        throw new Error("Unable to log out.");
    }
}
