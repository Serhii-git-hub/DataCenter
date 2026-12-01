import client from './client'
import type {User} from "../types/User.ts";


export async function login(username: string,
                            password: string): Promise<string>{
    const form = new URLSearchParams();
    form.append("username", username);
    form.append("password", password);
    const {data} = await client.post("/auth/login", form);
    return data.access_token;
}

export async function getMe(): Promise<User>{
    const {data} = await client.get("/auth/me");
    return data;
}