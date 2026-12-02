import {useAuth} from "../context/authcontex.tsx";
import type {Supplier} from "../types";
import {Form, Input} from "antd"
import CrudPage from "../components/CrudPage.tsx";
import {createSupplier, deleteSupplier, getSuppliers, updateSupplier} from "../api/api.ts";


export default function SupplierPage() {
    const {user} = useAuth()
    return (
        <CrudPage<Supplier>
            title = "Постачальник" rowKey="supplier_id" canEdit={user?.role === "admin"}
            columns={[
                {title: "ID", dataIndex: "supplier_id"},
                {title: "Назва", dataIndex: "name"},
                {title: "Контакти", dataIndex: "contact"},
            ]}
            load={getSuppliers} create={createSupplier} update={updateSupplier} remove={deleteSupplier}
            formItems={()=>{
                <>
                <Form.Item name="name" label="Назва" rules={[{ required: true, min: 3, max: 100 }]}><Input /></Form.Item>
                <Form.Item name="contact" label="Контакти" rules={[{ max: 100 }]}><Input /></Form.Item>
                </>
            }}/>
    )
}