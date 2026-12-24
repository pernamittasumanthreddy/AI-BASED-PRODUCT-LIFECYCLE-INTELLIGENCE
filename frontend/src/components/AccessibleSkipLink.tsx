export function AccessibleSkipLink({ targetId = "main-content" }: { targetId?: string }) {
  return (
    <a
      href={`#${targetId}`}
      className="sr-only focus:not-sr-only focus:fixed focus:top-4 focus:left-4 focus:z-[120] focus:px-4 focus:py-2 focus:rounded-full focus:bg-[#132A1F] focus:text-[#F7F3EC] focus:text-xs focus:font-mono focus:shadow-xl"
    >
      Skip to main content
    </a>
  );
}
