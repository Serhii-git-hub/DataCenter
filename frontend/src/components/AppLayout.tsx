import {Button, Layout, Menu} from 'antd';
import type {Role} from "../types";
import {useAuth} from "../context/AuthContex.tsx";
import {Outlet, useNavigate, useLocation} from "react-router-dom";

const {Header, Sider, Content} = Layout;
const ALL: Role[] = ["admin", 'storekeeper', 'master'];

const ITEMS: {key: string, label: string, roles: Role[]}[] = [
    { key: "/parts", label: "Комплектуючі", roles: ALL },
    { key: "/requests", label: "Заявки на ремонт", roles: ALL },
    { key: "/operations", label: "Операції", roles: ALL },
    { key: "/reports", label: "Звіти", roles: ALL },
    { key: "/categories", label: "Категорії", roles: ["admin"] },
    { key: "/suppliers", label: "Постачальники", roles: ["admin", "storekeeper"] },
    { key: "/users", label: "Користувачі", roles: ["admin"] },
]

export default function AppLayout() {
    const {user, logout} = useAuth()
    const navigate = useNavigate()
    const {pathname} = useLocation()

    const items = ITEMS.filter((i) => user && i.roles.includes(user.role)).map(({ key, label }) => ({ key, label }));

    return (
        <Layout style={{minHeight: '100vh'}}>
            <Sider theme="light" width={200}>
                <div style={{padding: 16, fontWeight: 600}} >Облік комплектуючих </div>
                <Menu mode="inline" selectedKeys = {[pathname]} items={items} onClick={(e) => navigate(e.key)} />
            </Sider>
        <Layout>
         <Header style={{background: "#fff", display: "flex", justifyContent: "flex-end" , alignItems: "center", gap:16}}>
             <span>{user?.full_name} ({user?.role})</span>
             <Button onClick={()=> {logout(); navigate("/login");}}>Вийти</Button>
         </Header>
            <Content style={{margin:16}}>
                <Outlet/>
        </Content>
        </Layout>
        </Layout>
    );
}
