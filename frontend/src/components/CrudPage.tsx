import { useCallback, useEffect, useState } from "react";
import type { ReactNode } from "react";
import { Button, Form, Modal, Popconfirm, Space, Table, message } from "antd";
import type { TableColumnsType } from "antd";
import { errorText } from "../api/api";

interface Props<T> {
    title: string;
    rowKey: string;
    columns: TableColumnsType<T>;
    load: () => Promise<T[]>;
    create: (v: Record<string, unknown>) => Promise<unknown>;
    update: (id: number, v: Record<string, unknown>) => Promise<unknown>;
    remove: (id: number) => Promise<unknown>;
    formItems: (editing: T | null) => ReactNode;
    canEdit: boolean;
}

export default function CrudPage<T extends object>(p: Props<T>) {
    const [rows, setRows] = useState<T[]>([]);
    const [loading, setLoading] = useState(false);
    const [open, setOpen] = useState(false);
    const [editing, setEditing] = useState<T | null>(null);
    const [form] = Form.useForm();

    const getId = (row: T) => (row as Record<string, unknown>)[p.rowKey] as number;

    const { load } = p;
    const reload = useCallback(async () => {
        setLoading(true);
        try {
            setRows(await load());
        } catch (e) {
            message.error(errorText(e));
        } finally {
            setLoading(false);
        }
    }, [load]);

    useEffect(() => { reload(); }, [reload]);

    useEffect(() => {
        if (open) {
            form.resetFields();
            if (editing) form.setFieldsValue(editing);
        }
    }, [open, editing, form]);

    const submit = async () => {
        const values = await form.validateFields();
        try {
            if (editing) await p.update(getId(editing), values);
            else await p.create(values);
            message.success("Збережено");
            setOpen(false);
            reload();
        } catch (e) {
            message.error(errorText(e));
        }
    };

    const del = async (row: T) => {
        try {
            await p.remove(getId(row));
            message.success("Видалено");
            reload();
        } catch (e) {
            message.error(errorText(e));
        }
    };

    const columns: TableColumnsType<T> = [...p.columns];
    if (p.canEdit) {
        columns.push({
            title: "Дії",
            render: (_, row) => (
                <Space>
                    <Button size="small" onClick={() => { setEditing(row); setOpen(true); }}>Редагувати</Button>
                    <Popconfirm title="Видалити запис?" onConfirm={() => del(row)}>
                        <Button size="small" danger>Видалити</Button>
                    </Popconfirm>
                </Space>
            ),
        });
    }

    return (
        <>
            <Space style={{ marginBottom: 16 }}>
                <h2 style={{ margin: 0 }}>{p.title}</h2>
                {p.canEdit && <Button type="primary" onClick={() => { setEditing(null); setOpen(true); }}>Додати</Button>}
            </Space>
            <Table dataSource={rows} columns={columns} rowKey={p.rowKey} loading={loading} />
            <Modal open={open} title={editing ? "Редагування" : "Створення"} okText="Зберегти"
                   cancelText="Скасувати" onOk={submit} onCancel={() => setOpen(false)}>
                <Form form={form} layout="vertical">{p.formItems(editing)}</Form>
            </Modal>
        </>
    );
}