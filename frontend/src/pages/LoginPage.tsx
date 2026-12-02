import {useAuth} from "../context/authcontex.tsx";
import {Navigate, useNavigate} from "react-router-dom";
import {errorText} from "../api/api.ts";
import {message, Card, Form, Input, Button} from "antd";


interface LoginValues {
    username: string,
    password: string,
}

export default function LoginPage() {
    const { user, signIn } = useAuth();
    const navigate = useNavigate();

    if(user) return <Navigate to="/" replace></Navigate>

    const onFinish = async (values: LoginValues) =>{
        try{
            await signIn(values.username, values.password);
            navigate("/");
        }catch(e) {
            message.error(errorText(e));
        }
    }
    return (
        <div style={{display: "flex", justifyContent: "center", marginTop: 120}}>
            <Card title="Login" style ={{width: 360}}>
                <Form layout="vertical" onFinish={onFinish}>
                    <Form.Item name="username" label='Login' rules={[{required: true, message: "Username is required"}]}>
                        <Input/>
                    </Form.Item>
                    <Form.Item name="password" label='Password' rules={[{required: true, message: "Password is required"}]}>
                        <Input.Password/>
                    </Form.Item>
                    <Button type="primary" htmlType ="submit" block>Enter
                    </Button>
                </Form>
            </Card>
        </div>
    );
}