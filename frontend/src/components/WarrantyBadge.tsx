export function WarrantyBadge({ expiryDate }: { expiryDate: string | null | undefined }) {
  if (!expiryDate) {
    return <span className="editorial-badge bg-beige-100 text-charcoal-600 dark:bg-charcoal-800 dark:text-sage-300">No Warranty</span>;
  }
  const days = Math.ceil((new Date(expiryDate).getTime() - Date.now()) / (1000 * 60 * 60 * 24));
  if (days < 0) {
    return <span className="editorial-badge bg-[#FCE2E0] text-[#91221A] dark:bg-[#361311] dark:text-[#FFA8A1]">Expired</span>;
  }
  if (days <= 90) {
    return <span className="editorial-badge bg-[#FBE8DA] text-[#9A4D22] dark:bg-[#331E12] dark:text-[#F2B38A]">Expires in {days}d</span>;
  }
  return <span className="editorial-badge bg-[#E7F0EA] text-[#1B3B2B] dark:bg-[#12261C] dark:text-[#A8D5B8]">Active Warranty</span>;
}
