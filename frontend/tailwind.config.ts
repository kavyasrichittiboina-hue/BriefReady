import type { Config } from "tailwindcss";
import animate from "tailwindcss-animate";

const token = (name: string) => `rgb(var(--${name}) / <alpha-value>)`;

export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        background: token("background"),
        foreground: token("foreground"),
        card: { DEFAULT: token("card"), foreground: token("foreground") },
        primary: { DEFAULT: token("primary"), foreground: token("primary-foreground") },
        accent: { DEFAULT: token("accent"), foreground: token("primary-foreground") },
        lavender: token("lavender"),
        muted: { DEFAULT: token("muted"), foreground: token("muted-foreground") },
        destructive: { DEFAULT: token("destructive"), foreground: token("primary-foreground") },
        border: token("border"),
        input: token("input"),
        ring: token("accent"),
      },
      borderRadius: {
        xl: "1rem",
        lg: "0.875rem",
        md: "0.625rem",
        sm: "0.45rem",
      },
      boxShadow: {
        soft: "0 2px 12px -2px rgba(15, 23, 66, 0.06), 0 1px 4px -1px rgba(15, 23, 66, 0.04)",
        card: "0 10px 30px -12px rgba(15, 23, 66, 0.12), 0 2px 8px -2px rgba(99, 102, 241, 0.06)",
        glow: "0 18px 42px -12px rgba(107, 92, 231, 0.28), 0 6px 16px -6px rgba(59, 130, 246, 0.18)",
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
        heading: ["Poppins", "system-ui", "sans-serif"],
      },
    },
  },
  plugins: [animate],
} satisfies Config;
