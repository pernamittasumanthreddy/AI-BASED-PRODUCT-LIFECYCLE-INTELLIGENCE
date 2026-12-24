import React from "react";

interface State {
  hasError: boolean;
  message: string;
}

export class ErrorBoundary extends React.Component<{ children: React.ReactNode }, State> {
  state: State = { hasError: false, message: "" };

  static getDerivedStateFromError(error: Error): State {
    return { hasError: true, message: error.message || "Unexpected rendering error." };
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="min-h-[60vh] flex items-center justify-center p-8">
          <div className="max-w-md w-full editorial-surface p-8 text-center space-y-4">
            <p className="font-mono text-[10px] uppercase tracking-[0.2em] text-copper-600">Runtime Safeguard</p>
            <h2 className="font-display text-2xl text-[#11241B] dark:text-[#F7F3EC]">Something went wrong</h2>
            <p className="text-xs text-[#5C7365] dark:text-[#A8B8AC]">{this.state.message}</p>
            <button
              onClick={() => this.setState({ hasError: false, message: "" })}
              className="editorial-btn-primary text-xs"
            >
              Try Again
            </button>
          </div>
        </div>
      );
    }
    return this.props.children;
  }
}
