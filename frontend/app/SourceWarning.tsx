// Sites where anyone can post, so a claim found there needs a second source
const UNVERIFIED = [
  "instagram.com", "facebook.com", "x.com", "twitter.com", "tiktok.com",
  "reddit.com", "youtube.com", "youtu.be", "threads.net", "quora.com",
];

export default function SourceWarning({ url }: { url?: string }) {
  let host = "";
  try {
    host = new URL(url ?? "").hostname.toLowerCase();
  } catch {
    return null; // not a full web address
  }
  const site = UNVERIFIED.find((d) => host === d || host.endsWith(`.${d}`));
  if (!site) return null;

  return (
    <span className="my-1 block rounded-md bg-amber-500/15 px-2 py-1 text-xs text-amber-300">
      ⚠️ Unverified source ({site}). Before relying on this, check the official announcement or an established news outlet.
    </span>
  );
}
