import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import api from "../services/api";

export default function Signup() {
    const [formData, setFormData] = useState({
        email: "",
        password: "",
        name: "",
        role: "user"
    });
    const navigate = useNavigate();

    const handleSubmit = async (e) => {
        e.preventDefault();
        try {
            await api.post("/register", formData);
            alert("Registration successful! Please login.");
            navigate("/");
        } catch (err) {
            alert("Registration failed. Email might be taken.");
        }
    };

    return (
        <div style={container}>
            <div style={card}>
                <h2 style={{ textAlign: "center", marginBottom: "20px" }}>Create an Account</h2>

                <form onSubmit={handleSubmit}>
                    <input
                        type="text"
                        placeholder="Full Name"
                        value={formData.name}
                        onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                        style={input}
                        required
                    />

                    <input
                        type="email"
                        placeholder="Email Address"
                        value={formData.email}
                        onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                        style={input}
                        required
                    />

                    <input
                        type="password"
                        placeholder="Password"
                        value={formData.password}
                        onChange={(e) => setFormData({ ...formData, password: e.target.value })}
                        style={input}
                        required
                    />

                    <div style={{ marginBottom: "20px" }}>
                        <p style={{ marginBottom: "5px", fontWeight: "bold" }}>I am a:</p>
                        <div style={{ display: "flex", gap: "20px" }}>
                            <label>
                                <input
                                    type="radio"
                                    name="role"
                                    value="user"
                                    checked={formData.role === "user"}
                                    onChange={(e) => setFormData({ ...formData, role: e.target.value })}
                                /> User (Client)
                            </label>
                            <label>
                                <input
                                    type="radio"
                                    name="role"
                                    value="photographer"
                                    checked={formData.role === "photographer"}
                                    onChange={(e) => setFormData({ ...formData, role: e.target.value })}
                                /> Photographer
                            </label>
                        </div>
                    </div>

                    <button type="submit" style={btn}>Sign Up</button>
                </form>

                <p style={{ marginTop: "20px", textAlign: "center" }}>
                    Already have an account? <Link to="/">Login</Link>
                </p>
            </div>
        </div>
    );
}

const container = {
    display: "flex",
    justifyContent: "center",
    alignItems: "center",
    height: "100vh",
    background: "#f3f4f6",
};

const card = {
    background: "white",
    padding: "30px",
    borderRadius: "8px",
    boxShadow: "0 4px 6px rgba(0,0,0,0.1)",
    width: "100%",
    maxWidth: "400px",
};

const input = {
    display: "block",
    width: "100%",
    padding: "10px",
    marginBottom: "15px",
    borderRadius: "4px",
    border: "1px solid #d1d5db",
    boxSizing: "border-box", // Fix padding width issue
};

const btn = {
    width: "100%",
    padding: "10px",
    background: "#2563eb",
    color: "white",
    border: "none",
    borderRadius: "4px",
    cursor: "pointer",
    fontSize: "16px",
    fontWeight: "bold",
};
