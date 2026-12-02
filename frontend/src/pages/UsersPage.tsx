import { Form, Input, Select } from "antd";
import CrudPage from "../components/CrudPage";
import { createUser, deleteUser, getUser, updateUser } from "../api/api";
import type { User } from "../types";

export default function UsersPage() {
    return (
        <CrudPage<User>
            title="Користувачі" rowKey="user_id" canEdit
            columns={[
                { title: "ID", dataIndex: "user_id" },
                { title: "ПІБ", dataIndex: "full_name" },
                { title: "Логін", dataIndex: "login" },
                { title: "Роль", dataIndex: "role" },
            ]}
            load={getUser} create={createUser} remove={deleteUser}
            update={(id, v) => updateUser(id, v.password ? v : { ...v, password: undefined })}
            formItems={(editing) => (
                <>
                    <Form.Item name="full_name" label="ПІБ" rules={[{ required: true, min: 3, max: 128 }]}><Input /></Form.Item>
                    <Form.Item name="login" label="Логін" rules={[{ required: true, min: 3, max: 100 }]}><Input /></Form.Item>
                    <Form.Item name="password" label={editing ? "Новий пароль (необов'язково)" : "Пароль"}
                               rules={[{ required: !editing, min: 6, max: 64 }]}><Input.Password /></Form.Item>
                    <Form.Item name="role" label="Роль" rules={[{ required: true }]}>
                        <Select options={[
                            { value: "admin", label: "Адміністратор" },
                            { value: "storekeeper", label: "Комірник" },
                            { value: "master", label: "Майстер" },
                        ]} />
                    </Form.Item>
                </>
            )}
        />
    );
}