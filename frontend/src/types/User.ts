export type Role = 'admin' | 'storekeeper' | 'master'

export interface User {
    user_id: number,
    full_name: string,
    login: string,
    role: Role,
}