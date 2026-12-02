import { useCallback, useEffect, useState } from "react";
import { Button, Form, Input, InputNumber, Modal, Popconfirm, Select, Space, Table, Tag, message } from "antd";
import type { TableColumnsType } from "antd";
import { createParts, deleteParts, errorText, getCategories, getParts, updateParts } from "../api/api";
import { useAuth } from "../context/AuthContex.tsx"
import type { Category, Page, Part } from "../types";

export default function PartsPage() {
    const { user } = useAuth();
    const canEdit = user?.role === "admin" || user?.role === "storekeeper";
    const isAdmin = user?.role === "admin";

    const [data, setData] = useState<Page<Part>>({ items: [], total: 0, limit: 20, offset: 0 });
    const [categories, setCategories] = useState<Category[]>([]);
    const [loading, setLoading] = useState(false);
    const [search, setSearch] = useState("");
    const [categoryId, setCategoryId] = useState<number | undefined>();
    const [page, setPage] = useState(1);
    const [pageSize, setPageSize] = useState(10);
    const [open, setOpen] = useState(false);
    const [editing, setEditing] = useState<Part | null>(null);
    const [form] = Form.useForm();

    const load = useCallback(async () => {
        setLoading(true);
        try {
            setData(await getParts({
                search: search || undefined, category_id: categoryId,
                limit: pageSize, offset: (page - 1) * pageSize,
            }));
        } catch (e) {
            message.error(errorText(e));
        } finally {
            setLoading(false);
        }
    }, [search, categoryId, page, pageSize]);

    useEffect(() => { load(); }, [load]);
    useEffect(() => { getCategories().then(setCategories).catch(() => {}); }, []);

    useEffect(() => {
        if (open) {
            form.resetFields();
            if (editing) form.setFieldsValue({ ...editing, price: Number(editing.price) });
        }
    }, [open, editing, form]);

    const submit = async () => {
        const values = await form.validateFields();
        try {
            if (editing) await updateParts(editing.part_id, values);
            else await createParts(values);
            message.success("Збережено");
            setOpen(false);
            load();
        } catch (e) {
            message.error(errorText(e));
        }
    };

    const del = async (id: number) => {
        try {
            await deleteParts(id);
            message.success("Видалено");
            load();
        } catch (e) {
            message.error(errorText(e));
        }
    };

    const catName = (id: number) => categories.find((c) => c.category_id === id)?.name ?? id;

    const columns: TableColumnsType<Part> = [
        { title: "Артикул", dataIndex: "sku" },
        { title: "Назва", dataIndex: "name" },
        { title: "Категорія", dataIndex: "category_id", render: catName },
        { title: "Ціна", dataIndex: "price", render: (v: string) => Number(v).toFixed(2) },
        { title: "Залишок", dataIndex: "quantity" },
        { title: "Резерв", dataIndex: "reserved" },
        {
            title: "Доступно", dataIndex: "available",
            render: (v: number, r) => (v <= r.min_stock ? <Tag color="red">{v}</Tag> : v),
        },
        { title: "Мін. запас", dataIndex: "min_stock" },
    ];
    if (canEdit) {
        columns.push({
            title: "Дії",
            render: (_, r) => (
                <Space>
                    <Button size="small" onClick={() => { setEditing(r); setOpen(true); }}>Редагувати</Button>
                    {isAdmin && (
                        <Popconfirm title="Видалити деталь?" onConfirm={() => del(r.part_id)}>
                            <Button size="small" danger>Видалити</Button>
                        </Popconfirm>
                    )}
                </Space>
            ),
        });
    }

    return (
        <>
            <Space style={{ marginBottom: 16 }} wrap>
                <h2 style={{ margin: 0 }}>Комплектуючі</h2>
                <Input.Search placeholder="Назва або артикул" allowClear style={{ width: 240 }}
                              onSearch={(v) => { setSearch(v); setPage(1); }} />
                <Select placeholder="Категорія" allowClear style={{ width: 180 }} value={categoryId}
                        options={categories.map((c) => ({ value: c.category_id, label: c.name }))}
                        onChange={(v) => { setCategoryId(v); setPage(1); }} />
                {canEdit && <Button type="primary" onClick={() => { setEditing(null); setOpen(true); }}>Додати</Button>}
            </Space>

            <Table dataSource={data.items} columns={columns} rowKey="part_id" loading={loading}
                   pagination={{
                       current: page, pageSize, total: data.total, showSizeChanger: true,
                       onChange: (p, s) => { setPage(p); setPageSize(s); },
                   }} />

            <Modal open={open} title={editing ? "Редагування деталі" : "Нова деталь"} okText="Зберегти"
                   cancelText="Скасувати" onOk={submit} onCancel={() => setOpen(false)}>
                <Form form={form} layout="vertical">
                    <Form.Item name="category_id" label="Категорія" rules={[{ required: true }]}>
                        <Select options={categories.map((c) => ({ value: c.category_id, label: c.name }))} />
                    </Form.Item>
                    <Form.Item name="name" label="Назва" rules={[{ required: true, min: 3, max: 150 }]}><Input /></Form.Item>
                    <Form.Item name="sku" label="Артикул" rules={[{ required: true, min: 3, max: 64 }]}><Input /></Form.Item>
                    <Form.Item name="price" label="Ціна" rules={[{ required: true }]}>
                        <InputNumber min={0} step={0.01} style={{ width: "100%" }} />
                    </Form.Item>
                    <Form.Item name="min_stock" label="Мінімальний запас" initialValue={0}>
                        <InputNumber min={0} style={{ width: "100%" }} />
                    </Form.Item>
                </Form>
            </Modal>
        </>
    );
}