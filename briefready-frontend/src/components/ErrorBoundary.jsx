import { Component } from "react";

export default class ErrorBoundary extends Component {
  state = { failed: false };
  static getDerivedStateFromError() { return { failed: true }; }
  render() {
    if (!this.state.failed) return this.props.children;
    return (
      <div style={{ maxWidth: 480, margin: "80px auto", padding: 20, fontFamily: "system-ui", textAlign: "center" }}>
        <h2>Something went wrong</h2>
        <p>Please reload the page and try again. Your request is not stored.</p>
        <button onClick={() => window.location.reload()}>Reload</button>
      </div>
    );
  }
}