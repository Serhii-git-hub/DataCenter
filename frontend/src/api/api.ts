import axios from "axios";
import client from "./client.ts"
import type {Category, Operation, Page, Part, RepairRequest, User, Supplier} from "../types"

type Body = Record<string, unknown>
const A = '/api_v1'

export function errorText(e: unknown) {
    if(axios.isAxiosError(e)) {
        const message = e.response?.data?.detail;
        if(typeof message === "string") {
            return message;
        }
        if(Array.isArray(message)) {
            return message.map((x) => x.msg).join(';')
        }

    }
    return 'Помилка запиту'
}

export async function login(username: string, password: string) {
    const form = new URLSearchParams();
    form.append("username", username);
    form.append("password", password);
    const {data} = await client.post("/auth/login", form);
    return data.access_token;
}

export async function getMe(): Promise<User>{
    const {data} = await client.get<User>("/auth/me");
    return data;
}

export const getCategories = async () => (await client.get<Category[]>(`${A}/categories/`)).data;
export const createCategories = (v: Body) => client.post(`${A}/categories/`, v);
export const updateCategories = (id: number, v: Body) => client.patch(`${A}/categories/${id}`, v);
export const deleteCategories = (id: number) => client.delete(`${A}/categories/${id}`);

export const getSuppliers = async () => (await client.get<Supplier[]>(`${A}/suppliers/`)).data;
export const createSupplier =  (v: Body) => client.post(`${A}/suppliers/`, v);
export const updateSupplier = (id: number, v: Body) => client.patch(`${A}/suppliers/${id}`, v);
export const deleteSupplier = (id: number) => client.delete(`${A}/suppliers/${id}`);

export const getUser = async () => (await client.get<User[]>(`${A}/users/`)).data;
export const createUser = (v: Body) => client.post(`${A}/users/`, v);
export const updateUser = (id:number, v: Body) => client.patch(`${A}/users/${id}`, v);
export const deleteUser = (id:number) => client.delete(`${A}/users/${id}`);

export const getParts = async(params: Body) => (await client.get<Page<Part>>(`${A}/parts/` , {params})).data;
export const createParts = (v: Body) => client.post(`${A}/parts/`, v);
export const updateParts = (id: number, v: Body) => client.patch(`${A}/parts/${id}`, v);
export const deleteParts = (id: number) => client.delete(`${A}/parts/${id}`);

export const getRepairRequest = async (params: Body) => (await client.get<Page<RepairRequest>>(`${A}/repair_requests/` , {params})).data;
export const createRepairRequest = (v: Body) => client.post(`${A}/repair_requests/`, v);
export const updateRepairRequest = (id: number, v: Body) => client.patch(`${A}/repair_requests/${id}`, v);
export const deleteRepairRequest = (id: number) => client.delete(`${A}/repair_requests/${id}`);

export const getOperations = async (params:Body) => (await client.get<Page<Operation>>(`${A}/operations/`, {params})).data;
export const createOperation = async (v: Body) => client.post(`${A}/operations/`, v);

export async function downloadPDF(path: string, params: Body, filename: string){
    const r = await client.get(path, {params, responseType: "blob"});
    const url = URL.createObjectURL(r.data);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
}
