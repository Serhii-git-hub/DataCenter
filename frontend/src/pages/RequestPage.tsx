import { useCallback, useEffect, useState } from "react";
import { Button, Form, Input, Modal, Popconfirm, Select, Space, Table, message } from "antd";
import type { TableColumnsType } from "antd";
import { createRepairRequest, deleteRepairRequest, errorText, getRepairRequest, updateRepairRequest } from "../api/api";
import { useAuth } from "../context/AuthContex.tsx"
import type { Page, RepairRequest } from "../types";

const STATUSES = [
    { value: "diagnostic", label: "Діагностика" },
    { value: "waiting_parts", label: "Очікує деталі" },
    { value: "in_process", label: "У ремонті" },
    { value: "done", label: "Готово" },
    { value: "issued", label: "Видано" },
];
const statusLabel = (v: string) => STATUSES.find((s) => s.value === v)?.label ?? v;

export default function RequestsPage() {
    const { user } = useAuth();
    const canEdit = user?.role === "admin" || user?.role === "master";
    const isAdmin = user?.role === "admin";

    const [data, setData] = useState<Page<RepairRequest>>({ items: [], total: 0, limit: 20, offset: 0 });
    const [loading, setLoading] = useState(false);
    const [search, setSearch] = useState("");
    const [status, setStatus] = useState<string | undefined>();
    const [page, setPage] = useState(1);
    const [pageSize, setPageSize] = useState(10);
    const [open, setOpen] = useState(false);
    const [editing, setEditing] = useState<RepairRequest | null>(null);
    const [form] = Form.useForm();

    const load = useCallback(async () => {
        setLoading(true);
        try {
            setData(await getRepairRequest({
                search: search || undefined, status,
                limit: pageSize, offset: (page - 1) * pageSize,
            }));
        } catch (e) {
            message.error(errorText(e));
        } finally {
            setLoading(false);
        }
    }, [search, status, page, pageSize]);

    useEffect(() => { load(); }, [load]);

    useEffect(() => {
        if (open) {
            form.resetFields();
            if (editing) form.setFieldsValue(editing);
        }
    }, [open, editing, form]);

    const submit = async () => {
        const values = await form.validateFields();
        try {
            if (editing) await updateRepairRequest(editing.request_id, values);
            else await createRepairRequest(values);
            message.success("Збережено");
            setOpen(false);
            load();
        } catch (e) {
            message.error(errorText(e));
        }
    };

    const del = async (id: number) => {
        try {
            await deleteRepairRequest(id);
            message.success("Видалено");
            load();
        } catch (e) {
            message.error(errorText(e));
        }
    };

    const columns: TableColumnsType<RepairRequest> = [
        { title: "№", dataIndex: "request_id" },
        { title: "Клієнт", dataIndex: "client_name" },
        { title: "Телефон", dataIndex: "phone" },
        { title: "Пристрій", dataIndex: "device" },
        { title: "Несправність", dataIndex: "fault_description" },
        { title: "Статус", dataIndex: "status", render: statusLabel },
        { title: "Створено", dataIndex: "created_at", render: (v: string) => new Date(v).toLocaleString("uk-UA") },
    ];
    if (canEdit) {
        columns.push({
            title: "Дії",
            render: (_, r) => (
                <Space>
                    <Button size="small" onClick={() => { setEditing(r); setOpen(true); }}>Редагувати</Button>
                    {isAdmin && (
                        <Popconfirm title="Видалити заявку?" onConfirm={() => del(r.request_id)}>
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
                <h2 style={{ margin: 0 }}>Заявки на ремонт</h2>
                <Input.Search placeholder="Клієнт або пристрій" allowClear style={{ width: 240 }}
                              onSearch={(v) => { setSearch(v); setPage(1); }} />
                <Select placeholder="Статус" allowClear style={{ width: 180 }} options={STATUSES}
                        onChange={(v) => { setStatus(v); setPage(1); }} />
                {canEdit && <Button type="primary" onClick={() => { setEditing(null); setOpen(true); }}>Нова заявка</Button>}
            </Space>

            <Table dataSource={data.items} columns={columns} rowKey="request_id" loading={loading}
                   pagination={{
                       current: page, pageSize, total: data.total, showSizeChanger: true,
                       onChange: (p, s) => { setPage(p); setPageSize(s); },
                   }} />

            <Modal open={open} title={editing ? "Редагування заявки" : "Нова заявка"} okText="Зберегти"
                   cancelText="Скасувати" onOk={submit} onCancel={() => setOpen(false)}>
                <Form form={form} layout="vertical">
                    <Form.Item name="client_name" label="Клієнт" rules={[{ required: true, min: 3, max: 100 }]}><Input /></Form.Item>
                    <Form.Item name="phone" label="Телефон" rules={[{ required: true, min: 3, max: 32 }]}><Input /></Form.Item>
                    <Form.Item name="device" label="Пристрій" rules={[{ required: true, min: 3, max: 100 }]}><Input /></Form.Item>
                    <Form.Item name="fault_description" label="Несправність" rules={[{ required: true, min: 3, max: 1000 }]}>
                        <Input.TextArea rows={3} />
                    </Form.Item>
                    {editing && <Form.Item name="status" label="Статус"><Select options={STATUSES} /></Form.Item>}
                </Form>
            </Modal>
        </>
    );
}