import { useCallback, useEffect, useState } from "react";
import { Button, Card, Form, Input, InputNumber, Select, Space, Table, message } from "antd";
import type { TableColumnsType } from "antd";
import { createOperation, errorText, getOperations, getParts, getRepairRequest, getSuppliers } from "../api/api";
import { useAuth } from "../context/AuthContex.tsx"
import type { Operation, Page, Part, RepairRequest, Supplier } from "../types";

const TYPES = [
    { value: "receipt", label: "Надходження" },
    { value: "reserve", label: "Резерв" },
    { value: "unreserve", label: "Зняття резерву" },
    { value: "issue", label: "Видача в ремонт" },
    { value: "write_off", label: "Списання" },
];
const typeLabel = (v: string) => TYPES.find((t) => t.value === v)?.label ?? v;
const WITH_REQUEST = ["reserve", "unreserve", "issue"];

export default function OperationsPage() {
    const { user } = useAuth();
    const isMaster = user?.role === "master";
    const canSeeJournal = !isMaster;

    const [parts, setParts] = useState<Part[]>([]);
    const [suppliers, setSuppliers] = useState<Supplier[]>([]);
    const [requests, setRequests] = useState<RepairRequest[]>([]);
    const [journal, setJournal] = useState<Page<Operation>>({ items: [], total: 0, limit: 20, offset: 0 });
    const [loading, setLoading] = useState(false);
    const [typeFilter, setTypeFilter] = useState<string | undefined>();
    const [page, setPage] = useState(1);
    const [pageSize, setPageSize] = useState(10);
    const [form] = Form.useForm();
    const type = Form.useWatch("type", form);

    const loadParts = useCallback(() => {
        getParts({ limit: 100, offset: 0 }).then((r) => setParts(r.items)).catch((e) => message.error(errorText(e)));
    }, []);

    const loadJournal = useCallback(async () => {
        if (!canSeeJournal) return;
        setLoading(true);
        try {
            setJournal(await getOperations({
                type_of: typeFilter, limit: pageSize, offset: (page - 1) * pageSize,
            }));
        } catch (e) {
            message.error(errorText(e));
        } finally {
            setLoading(false);
        }
    }, [canSeeJournal, typeFilter, page, pageSize]);

    useEffect(() => {
        loadParts();
        getRepairRequest({ limit: 100, offset: 0 }).then((r) => setRequests(r.items)).catch(() => {});
        if (canSeeJournal) getSuppliers().then(setSuppliers).catch(() => {});
    }, [loadParts, canSeeJournal]);

    useEffect(() => { loadJournal(); }, [loadJournal]);

    const submit = async (v: Record<string, unknown>) => {
        const payload: Record<string, unknown> = { part_id: v.part_id, type: v.type, quantity: v.quantity };
        if (v.type === "receipt") {
            payload.supplier_id = v.supplier_id;
            payload.price = v.price;
        }
        if (WITH_REQUEST.includes(v.type as string)) payload.request_id = v.request_id;
        if (v.type === "write_off") payload.reason = v.reason;

        try {
            await createOperation(payload);
            message.success("Операцію виконано");
            form.resetFields();
            loadParts();
            loadJournal();
        } catch (e) {
            message.error(errorText(e));
        }
    };

    const typeOptions = isMaster ? TYPES.filter((t) => ["reserve", "unreserve"].includes(t.value)) : TYPES;
    const partName = (id: number) => parts.find((p) => p.part_id === id)?.name ?? id;

    const columns: TableColumnsType<Operation> = [
        { title: "ID", dataIndex: "operation_id" },
        { title: "Дата", dataIndex: "created_at", render: (v: string) => new Date(v).toLocaleString("uk-UA") },
        { title: "Тип", dataIndex: "type", render: typeLabel },
        { title: "Деталь", dataIndex: "part_id", render: partName },
        { title: "Кількість", dataIndex: "quantity" },
        { title: "Заявка", dataIndex: "request_id" },
        { title: "Постачальник", dataIndex: "supplier_id" },
        { title: "Ціна", dataIndex: "price", render: (v: string | null) => (v ? Number(v).toFixed(2) : "") },
        { title: "Причина", dataIndex: "reason" },
    ];

    return (
        <>
            <Card title="Нова операція" style={{ marginBottom: 16 }}>
                <Form form={form} layout="vertical" onFinish={submit} style={{ maxWidth: 480 }}>
                    <Form.Item name="type" label="Тип операції" rules={[{ required: true }]}>
                        <Select options={typeOptions} />
                    </Form.Item>
                    <Form.Item name="part_id" label="Деталь" rules={[{ required: true }]}>
                        <Select showSearch optionFilterProp="label"
                                options={parts.map((p) => ({
                                    value: p.part_id, label: `${p.sku} / ${p.name} (доступно: ${p.available})`,
                                }))} />
                    </Form.Item>
                    <Form.Item name="quantity" label="Кількість" rules={[{ required: true }]}>
                        <InputNumber min={1} style={{ width: "100%" }} />
                    </Form.Item>
                    {type === "receipt" && (
                        <>
                            <Form.Item name="supplier_id" label="Постачальник" rules={[{ required: true }]}>
                                <Select options={suppliers.map((s) => ({ value: s.supplier_id, label: s.name }))} />
                            </Form.Item>
                            <Form.Item name="price" label="Закупівельна ціна">
                                <InputNumber min={0} step={0.01} style={{ width: "100%" }} />
                            </Form.Item>
                        </>
                    )}
                    {WITH_REQUEST.includes(type) && (
                        <Form.Item name="request_id" label="Заявка" rules={[{ required: true }]}>
                            <Select options={requests.map((r) => ({
                                value: r.request_id, label: `№${r.request_id}: ${r.client_name}, ${r.device}`,
                            }))} />
                        </Form.Item>
                    )}
                    {type === "write_off" && (
                        <Form.Item name="reason" label="Причина"><Input /></Form.Item>
                    )}
                    <Button type="primary" htmlType="submit">Виконати</Button>
                </Form>
            </Card>

            {canSeeJournal && (
                <>
                    <Space style={{ marginBottom: 16 }}>
                        <h2 style={{ margin: 0 }}>Журнал операцій</h2>
                        <Select placeholder="Тип" allowClear style={{ width: 200 }} options={TYPES}
                                onChange={(v) => { setTypeFilter(v); setPage(1); }} />
                    </Space>
                    <Table dataSource={journal.items} columns={columns} rowKey="operation_id" loading={loading}
                           pagination={{
                               current: page, pageSize, total: journal.total, showSizeChanger: true,
                               onChange: (p, s) => { setPage(p); setPageSize(s); },
                           }} />
                </>
            )}
        </>
    );
}