export type Role = 'admin' | 'storekeeper' | 'master';

export interface User {
    user_id: number,
    full_name: string,
    login: string,
    role: Role,
}

export interface Page<T>{
    items: T[],
    total: number,
    limit: number,
    offset: number,
}

export interface Category {
    category_id: number,
    name: string,
}

export type OperationType = 'reserve' | 'unreserve' | 'write_off' | 'issue' | 'receipt' ;

export interface Operation{
    operation_id: number,
    part_id: number,
    user_id: number,
    supplier_id: number | null,
    request_id: number | null,
    type: OperationType,
    quantity: number,
    price: string | null,
    reason: string | null,
    created_at: string
}

export interface Part{
    part_id: number,
    category_id: number,
    name: string,
    sku: string,
    price: string,
    quantity: number,
    reserved: number,
    min_stock: number,
    available: number,
}

export interface Supplier{
    supplier_id: number,
    name: string,
    contact: string | null,
}

export type Status = "diagnostic" | "waiting_parts" | "in_process" | "done" | "issued";

export interface RepairRequest{
    request_id: number,
    user_id: number,
    client_name: string,
    phone: string,
    device: string,
    fault_description: string,
    status: Status,
    created_at: string
}