import { createRoot } from "react-dom/client";
import App from "./App";
import "./styles.css";

// No StrictMode: the bootstrap code is single-use and must be exchanged exactly once.
createRoot(document.getElementById("root")!).render(<App />);
