export function BrandMark({ light = false, size = 32 }: { light?: boolean; size?: number }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 40 40"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden="true"
    >
      <circle
        cx="20"
        cy="20"
        r="16.5"
        stroke={light ? "#E4DAC7" : "#1B3B2B"}
        strokeWidth="1.75"
        strokeDasharray="18 6"
      />
      <path
        d="M20 7.5C26.9 7.5 32.5 13.1 32.5 20C32.5 23.2 31.3 26.2 29.2 28.4"
        stroke="#B86F43"
        strokeWidth="2.4"
        strokeLinecap="round"
      />
      <path
        d="M20 32.5C13.1 32.5 7.5 26.9 7.5 20C7.5 16.8 8.7 13.8 10.8 11.6"
        stroke={light ? "#A8B8AC" : "#2D5F46"}
        strokeWidth="2.4"
        strokeLinecap="round"
      />
      <circle cx="20" cy="20" r="4.2" fill="#B86F43" />
    </svg>
  );
}
