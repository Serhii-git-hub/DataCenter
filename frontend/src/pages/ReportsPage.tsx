/* eslint-disable @typescript-eslint/no-explicit-any */
import { useEffect, useState } from "react";
import { Button, DatePicker, Select, Space, Table, message } from "antd";
import type { TableColumnsType } from "antd";
import type { Dayjs } from "dayjs";
import client from "../api/client";
import { downloadPDF, errorText, getCategories } from "../api/api";
import { useAuth } from "../context/AuthContex.tsx";
import type { Category, Role } from "../types";

interface ReportCfg {
    title: string;
    path: string;
    pdf: string;
    roles: Role[];
    columns: TableColumnsType<any>;
    summary: (d: any) => string;
    category?: boolean;
    dates?: boolean;
    typeFilter?: boolean;
}

const REPORTS: Record<string, ReportCfg> = {
    stock: {
        title: "Залишки комплектуючих", path: "/api_v1/reports/stock", pdf: "stock_report.pdf",
        roles: ["admin", "storekeeper", "master"], category: true,
        columns: [
            { title: "Артикул", dataIndex: "sku" }, { title: "Назва", dataIndex: "name" },
            { title: "Категорія", dataIndex: "category" }, { title: "Залишок", dataIndex: "quantity" },
            { title: "Резерв", dataIndex: "reserved" },
        ],
        summary: (d) => `Усього позицій: ${d.total_items}`,
    },
    shortage: {
        title: "Дефіцит комплектуючих", path: "/api_v1/reports/shortage", pdf: "shortage_report.pdf",
        roles: ["admin", "storekeeper"],
        columns: [
            { title: "Артикул", dataIndex: "sku" }, { title: "Назва", dataIndex: "name" },
            { title: "Доступно", dataIndex: "available" }, { title: "Мін. запас", dataIndex: "min_stock" },
        ],
        summary: (d) => `Позицій у дефіциті: ${d.total_items}`,
    },
    movements: {
        title: "Журнал руху", path: "/api_v1/reports/movements", pdf: "movements_report.pdf",
        roles: ["admin", "storekeeper"], dates: true, typeFilter: true,
        columns: [
            { title: "Дата й час", dataIndex: "created_at", render: (v: string) => new Date(v).toLocaleString("uk-UA") },
            { title: "Тип", dataIndex: "type" }, { title: "Деталь", dataIndex: "part_name" },
            { title: "Кількість", dataIndex: "quantity" }, { title: "Виконавець", dataIndex: "user_name" },
        ],
        summary: (d) =>
            `Операцій: ${d.total_operations}. За типами: ` +
            (Object.entries(d.by_type).map(([k, v]) => `${k}: ${v}`).join(", ") || "-"),
    },
    usage: {
        title: "Використання за заявками", path: "/api_v1/reports/request-usage", pdf: "request_usage_report.pdf",
        roles: ["admin"], dates: true,
        columns: [
            { title: "Заявка", dataIndex: "request_id" }, { title: "Пристрій", dataIndex: "device" },
            { title: "Деталь", dataIndex: "part_name" }, { title: "Кількість", dataIndex: "quantity" },
        ],
        summary: (d) => `Видано всього: ${d.total_quantity}`,
    },
};

const OP_TYPES = ["receipt", "reserve", "unreserve", "issue", "write_off"].map((t) => ({ value: t, label: t }));
const FMT = "YYYY-MM-DDTHH:mm:ss";

export default function ReportsPage() {
    const { user } = useAuth();
    const available = Object.entries(REPORTS).filter(([, r]) => user && r.roles.includes(user.role));

    const [key, setKey] = useState<string>(available[0]?.[0] ?? "stock");
    const [categories, setCategories] = useState<Category[]>([]);
    const [categoryId, setCategoryId] = useState<number | undefined>();
    const [opType, setOpType] = useState<string | undefined>();
    const [range, setRange] = useState<[Dayjs | null, Dayjs | null] | null>(null);
    const [result, setResult] = useState<{ rows: any[]; summary: string } | null>(null);
    const [loading, setLoading] = useState(false);

    const cfg = REPORTS[key];

    useEffect(() => { getCategories().then(setCategories).catch(() => {}); }, []);

    const buildParams = () => {
        const params: Record<string, unknown> = {};
        if (cfg.category && categoryId) params.category_id = categoryId;
        if (cfg.typeFilter && opType) params.type_of = opType;
        if (cfg.dates && range?.[0] && range?.[1]) {
            params.date_from = range[0].startOf("day").format(FMT);
            params.date_to = range[1].endOf("day").format(FMT);
        }
        return params;
    };

    const generate = async () => {
        setLoading(true);
        try {
            const { data } = await client.get(cfg.path, { params: buildParams() });
            setResult({ rows: data.rows, summary: cfg.summary(data) });
        } catch (e) {
            message.error(errorText(e));
        } finally {
            setLoading(false);
        }
    };

    const pdf = async () => {
        try {
            await downloadPDF(`${cfg.path}/pdf`, buildParams(), cfg.pdf);
        } catch {
            message.error("Не вдалося завантажити PDF");
        }
    };

    return (
        <>
            <Space style={{ marginBottom: 16 }} wrap>
    <h2 style={{ margin: 0 }}>Звіти</h2>
    <Select value={key} style={{ width: 260 }}
    options={available.map(([k, r]) => ({ value: k, label: r.title }))}
    onChange={(v) => { setKey(v); setResult(null); }} />
    {cfg.category && (
        <Select placeholder="Категорія" allowClear style={{ width: 180 }}
        options={categories.map((c) => ({ value: c.category_id, label: c.name }))}
        onChange={setCategoryId} />
    )}
    {cfg.typeFilter && <Select placeholder="Тип операції" allowClear style={{ width: 160 }} options={OP_TYPES} onChange={setOpType} />}
        {cfg.dates && <DatePicker.RangePicker onChange={(v) => setRange(v)} />}
        <Button type="primary" onClick={generate} loading={loading}>Сформувати</Button>
            <Button onClick={pdf}>Завантажити PDF</Button>
        </Space>

            {result && (
                <>
                    <Table dataSource={result.rows} columns={cfg.columns} rowKey={(_, i) => String(i)} pagination={false} />
            <p style={{ marginTop: 12, fontWeight: 600 }}>{result.summary}</p>
            </>
            )}
            </>
        );
        }