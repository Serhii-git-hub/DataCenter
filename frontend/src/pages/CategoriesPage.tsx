import { Form, Input } from "antd";
import CrudPage from "../components/CrudPage";
import { createCategories, deleteCategories, getCategories, updateCategories } from "../api/api";
import type { Category } from "../types";

export default function CategoriesPage() {
    return (
        <CrudPage<Category>
            title="Категорії" rowKey="category_id" canEdit
            columns={[{ title: "ID", dataIndex: "category_id" }, { title: "Назва", dataIndex: "name" }]}
            load={getCategories} create={createCategories} update={updateCategories} remove={deleteCategories}
            formItems={() => (
                <Form.Item name="name" label="Назва" rules={[{ required: true, min: 3, max: 64 }]}><Input /></Form.Item>
            )}
        />
    );
}