import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { ConfigProvider } from "antd";
import ukUA from "antd/locale/uk_UA";
import App from "./App";


createRoot(document.getElementById("root")!).render(
    <StrictMode>
        <ConfigProvider locale={ukUA}>
            <App />
        </ConfigProvider>
    </StrictMode>
);
