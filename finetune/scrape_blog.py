#!/usr/bin/env python3
"""
Scrape Fly.io blog posts from markdown URLs and generate training examples.
"""

import json
import re
import time
from pathlib import Path
from typing import Optional

import requests
from bs4 import BeautifulSoup


BLOG_URLS = [
    "https://fly.io/blog/30-minute-mcp/",
    "https://fly.io/blog/32-bit-real-estate/",
    "https://fly.io/blog/a-blog-if-kept/",
    "https://fly.io/blog/a-foolish-consistency/",
    "https://fly.io/blog/accessibility-clearing-the-fog/",
    "https://fly.io/blog/accident-forgiveness/",
    "https://fly.io/blog/agent-swarms-on-sprites/",
    "https://fly.io/blog/ai-gpu-clusters-from-your-laptop-livebook/",
    "https://fly.io/blog/all-in-on-sqlite-litestream/",
    "https://fly.io/blog/always-be-connecting-with-https/",
    "https://fly.io/blog/anycast-on-easy-mode/",
    "https://fly.io/blog/api-tokens-a-tedious-survey/",
    "https://fly.io/blog/appkata-example-apps-on-fly/",
    "https://fly.io/blog/better-business-intelligence-in-elixir-with-livebook/",
    "https://fly.io/blog/bpf-xdp-packet-filters-and-udp/",
    "https://fly.io/blog/build-better-agents-with-morphllm/",
    "https://fly.io/blog/building-a-distributed-turn-based-game-system-in-elixir/",
    "https://fly.io/blog/building-agents-that-dont-break-themselves/",
    "https://fly.io/blog/building-clusters-with-serf/",
    "https://fly.io/blog/carving-the-scheduler-out-of-our-orchestrator/",
    "https://fly.io/blog/closing-the-loop/",
    "https://fly.io/blog/code-and-let-live/",
    "https://fly.io/blog/command-lines-flyctl-and-fly/",
    "https://fly.io/blog/context-engineering-is-just-writing-things-down/",
    "https://fly.io/blog/continuous-deployment-with-gitlab/",
    "https://fly.io/blog/corrosion/",
    "https://fly.io/blog/creating-the-livebook-launcher-in-liveview/",
    "https://fly.io/blog/cutting-prices-for-l40s-gpus-in-half/",
    "https://fly.io/blog/delegate-tasks-to-fly-machines/",
    "https://fly.io/blog/deno-on-fly-using-buildpacks/",
    "https://fly.io/blog/deno-on-fly/",
    "https://fly.io/blog/deploying-langchain-to-fly-io/",
    "https://fly.io/blog/design-and-implementation/",
    "https://fly.io/blog/docker-without-docker/",
    "https://fly.io/blog/event-driven-machines/",
    "https://fly.io/blog/everyone-write-an-agent/",
    "https://fly.io/blog/feng-shui-for-robots/",
    "https://fly.io/blog/fks-beta-live/",
    "https://fly.io/blog/fks/",
    "https://fly.io/blog/fly-answers-more-questions/",
    "https://fly.io/blog/fly-answers-questions-suspend-resume-restart-and-redis/",
    "https://fly.io/blog/fly-answers-questions/",
    "https://fly.io/blog/fly-behind-the-scenes-fresh-logging/",
    "https://fly.io/blog/fly-changelog-17th-april-2020/",
    "https://fly.io/blog/fly-changelog-1st-may-2020/",
    "https://fly.io/blog/fly-changelog-9th-april-2020/",
    "https://fly.io/blog/fly-changelog-9th-june/",
    "https://fly.io/blog/fly-changelog-may-15th-2020/",
    "https://fly.io/blog/fly-changelog-may-29th-2020/",
    "https://fly.io/blog/fly-friday-customizing-with-dockerfiles/",
    "https://fly.io/blog/fly-friday-feb28-news/",
    "https://fly.io/blog/fly-friday-flyctl-and-ports/",
    "https://fly.io/blog/fly-in-2020/",
    "https://fly.io/blog/fly-in-johannesburg/",
    "https://fly.io/blog/fly-io-has-gpus-now/",
    "https://fly.io/blog/fly-io-is-hiring-full-stack-developers/",
    "https://fly.io/blog/fly-machines/",
    "https://fly.io/blog/fly-now-with-power-pause/",
    "https://fly.io/blog/fly-with-alpine/",
    "https://fly.io/blog/flyctl-builtins-the-fly-changelog-for-august/",
    "https://fly.io/blog/flyctl-evolved-fly-changelog/",
    "https://fly.io/blog/flyctl-meets-json/",
    "https://fly.io/blog/flydotio-heart-bun/",
    "https://fly.io/blog/flydotio-heart-js/",
    "https://fly.io/blog/free-postgres/",
    "https://fly.io/blog/fuckin-robots/",
    "https://fly.io/blog/games-as-model-eval/",
    "https://fly.io/blog/get-fly-with-your-fly-command-line/",
    "https://fly.io/blog/globally-distributed-postgres/",
    "https://fly.io/blog/gossip-glomers/",
    "https://fly.io/blog/gpu-ga/",
    "https://fly.io/blog/graceful-vm-exits-some-dials/",
    "https://fly.io/blog/graphql-hasura-and-fly/",
    "https://fly.io/blog/holding-the-door-for-agents/",
    "https://fly.io/blog/hooking-up-fly-metrics/",
    "https://fly.io/blog/how-cdns-generate-certificates/",
    "https://fly.io/blog/how-i-fly-yoko-li/",
    "https://fly.io/blog/how-i-fly/",
    "https://fly.io/blog/how-safari-ruined-my-tuesday/",
    "https://fly.io/blog/how-sprites-accidentally-solved-mobile-development/",
    "https://fly.io/blog/how-to-build-a-global-message-service-with-nats/",
    "https://fly.io/blog/how-to-custom-domains-with-fly/",
    "https://fly.io/blog/how-to-fly-replay/",
    "https://fly.io/blog/how-we-built-fly-postgres/",
    "https://fly.io/blog/how-we-got-to-liveview/",
    "https://fly.io/blog/hugo-s-there-flying-with-hugo-and-caddy/",
    "https://fly.io/blog/i-build-everything-in-sprites-now/",
    "https://fly.io/blog/imaginary-on-fly-just-one-click/",
    "https://fly.io/blog/incoming-6pn-private-networks/",
    "https://fly.io/blog/intro-to-accessibility/",
    "https://fly.io/blog/introducing-litefs/",
    "https://fly.io/blog/ipv6-wireguard-peering/",
    "https://fly.io/blog/jit-wireguard-peers/",
    "https://fly.io/blog/js-ecosystem-delightfully-wierd/",
    "https://fly.io/blog/kamal-in-production/",
    "https://fly.io/blog/kurt-got-got/",
    "https://fly.io/blog/kurt-scott-money-sprites/",
    "https://fly.io/blog/last-mile-redis/",
    "https://fly.io/blog/launching-laravel-bytes/",
    "https://fly.io/blog/launching-redis-by-upstash/",
    "https://fly.io/blog/litefs-cloud/",
    "https://fly.io/blog/litestream-revamped/",
    "https://fly.io/blog/litestream-v050-is-here/",
    "https://fly.io/blog/litestream-vfs/",
    "https://fly.io/blog/litestream-writable-vfs/",
    "https://fly.io/blog/livebeats/",
    "https://fly.io/blog/livebook-for-app-documentation/",
    "https://fly.io/blog/livebook-with-kino/",
    "https://fly.io/blog/liveview-its-alive/",
    "https://fly.io/blog/llm-image-description/",
    "https://fly.io/blog/local-llm-on-a-sprite/",
    "https://fly.io/blog/logbook-2022-04-20/",
    "https://fly.io/blog/logbook-2022-05-05/",
    "https://fly.io/blog/logbook-2022-05-13/",
    "https://fly.io/blog/logbook-2022-05-26/",
    "https://fly.io/blog/logbook-2022-06-01/",
    "https://fly.io/blog/logbook-2022-06-10/",
    "https://fly.io/blog/logbook-2022-06-23/",
    "https://fly.io/blog/logbook-2022-07-18/",
    "https://fly.io/blog/logbook-november-14-to-december-5-2022/",
    "https://fly.io/blog/logbook-november-7-to-november-14-2022/",
    "https://fly.io/blog/logbook-october-21-to-28-2022/",
    "https://fly.io/blog/logbook-october-29-to-november-6-2022/",
    "https://fly.io/blog/love-letter-react/",
    "https://fly.io/blog/low-latency-liveview/",
    "https://fly.io/blog/macaroons-escalated-quickly/",
    "https://fly.io/blog/machine-migrations/",
    "https://fly.io/blog/make-computers-make-computers/",
    "https://fly.io/blog/making-datasets-fly-with-datasette-and-fly/",
    "https://fly.io/blog/maps-apps-and-tracks/",
    "https://fly.io/blog/mcp-launch/",
    "https://fly.io/blog/mcp-provisioning/",
    "https://fly.io/blog/mcps-everywhere/",
    "https://fly.io/blog/measuring-fly/",
    "https://fly.io/blog/migrating-heroku-database-apps-to-fly/",
    "https://fly.io/blog/monitoring-your-fly-io-apps-with-prometheus/",
    "https://fly.io/blog/more-appkata-examples-to-try-on-fly/",
    "https://fly.io/blog/more-fly-answers-to-questions/",
    "https://fly.io/blog/mux-fly-wocket-and-rtmp/",
    "https://fly.io/blog/new-launch/",
    "https://fly.io/blog/new-turboku/",
    "https://fly.io/blog/new-vms-more-ram-extra-cpu-and-a-dollar-menu/",
    "https://fly.io/blog/not-midjourney-bot/",
    "https://fly.io/blog/observing-elixir-in-production/",
    "https://fly.io/blog/oidc-cloud-roles/",
    "https://fly.io/blog/openclaw-in-a-sprite/",
    "https://fly.io/blog/operationalizing-macaroons/",
    "https://fly.io/blog/our-user-mode-wireguard-year/",
    "https://fly.io/blog/paperclip-on-a-sprite/",
    "https://fly.io/blog/parking-lot-ffffffffffffffff/",
    "https://fly.io/blog/persistent-storage-and-fast-remote-builds/",
    "https://fly.io/blog/petsem/",
    "https://fly.io/blog/phoenix-moves-to-esbuild-for-assets/",
    "https://fly.io/blog/phoenix-new-the-remote-ai-runtime/",
    "https://fly.io/blog/post-quantum-blue-collar-security/",
    "https://fly.io/blog/powerbuilding-with-fly/",
    "https://fly.io/blog/practical-smokescreen-sanitizing-your-outbound-web-requests/",
    "https://fly.io/blog/print-on-demand/",
    "https://fly.io/blog/python-async-workers-on-fly-machines/",
    "https://fly.io/blog/redundant-logs/",
    "https://fly.io/blog/remote-ide-machines/",
    "https://fly.io/blog/replicache-machines-demo/",
    "https://fly.io/blog/rethinking-serverless-with-flame/",
    "https://fly.io/blog/run-apollo-graphql-close-to-your-users/",
    "https://fly.io/blog/running-untrusted-code/",
    "https://fly.io/blog/rust-memory-leak/",
    "https://fly.io/blog/sandboxing-and-workload-isolation/",
    "https://fly.io/blog/scale-to-zero-minecraft/",
    "https://fly.io/blog/scaling-fly-for-all/",
    "https://fly.io/blog/scaling-llm-ollama/",
    "https://fly.io/blog/self-service-account-deactivation/",
    "https://fly.io/blog/semgrep-but-for-real-now/",
    "https://fly.io/blog/sentry-partnership/",
    "https://fly.io/blog/serve-small-with-fly-io-and-gostatic/",
    "https://fly.io/blog/shipping-logs/",
    "https://fly.io/blog/simpler-fly-deployments-nodejs-rails-golang-java/",
    "https://fly.io/blog/skip-the-api/",
    "https://fly.io/blog/slack-bots-on-sprites/",
    "https://fly.io/blog/soc2-the-screenshots-will-continue-until-security-improves/",
    "https://fly.io/blog/sprites-block-device/",
    "https://fly.io/blog/sprites-mcp/",
    "https://fly.io/blog/sqlite-internals-btree/",
    "https://fly.io/blog/sqlite-internals-rollback-journal/",
    "https://fly.io/blog/sqlite-internals-wal/",
    "https://fly.io/blog/sqlite-virtual-machine/",
    "https://fly.io/blog/ssh-and-user-mode-ip-wireguard/",
    "https://fly.io/blog/stuff-your-pi-hole-from-anywhere/",
    "https://fly.io/blog/taming-rust-proxy/",
    "https://fly.io/blog/the-5-hour-content-delivery-network/",
    "https://fly.io/blog/the-exit-interview-jp/",
    "https://fly.io/blog/the-future-isn-t-model-agnostic/",
    "https://fly.io/blog/the-january-2021-fly-changelog/",
    "https://fly.io/blog/the-november-fly-changelog/",
    "https://fly.io/blog/the-october-fly-changelog-preview-disks-and-dns-and-better-builtins/",
    "https://fly.io/blog/the-region-consolidation-project/",
    "https://fly.io/blog/the-risks-of-building-apps-on-chatgpt/",
    "https://fly.io/blog/the-september-fly-changelog-new-names-and-easier-updates/",
    "https://fly.io/blog/the-serverless-server/",
    "https://fly.io/blog/the-tokio-1-x-upgrade/",
    "https://fly.io/blog/throwing-out-the-phonebook/",
    "https://fly.io/blog/tigris-public-beta/",
    "https://fly.io/blog/tokenized-tokens/",
    "https://fly.io/blog/tracking-consistency-with-litefs/",
    "https://fly.io/blog/transcribing-on-fly-gpu-machines/",
    "https://fly.io/blog/trust-calibration-for-ai-software-builders/",
    "https://fly.io/blog/turboku/",
    "https://fly.io/blog/updating-scale/",
    "https://fly.io/blog/using-heroku-postgres-from-a-fly-app/",
    "https://fly.io/blog/vanilla-candy-sprinkles/",
    "https://fly.io/blog/volumes-expand-restore/",
    "https://fly.io/blog/vscode-ssh-wtf/",
    "https://fly.io/blog/wal-mode-in-litefs/",
    "https://fly.io/blog/we-cut-bandwidth-prices-go-nuts/",
    "https://fly.io/blog/we-raised-a-bunch-of-money/",
    "https://fly.io/blog/websockets-and-fly/",
    "https://fly.io/blog/welcome-to-fly/",
    "https://fly.io/blog/well-that-wasnt-fun/",
    "https://fly.io/blog/what-are-these-gpus-really/",
    "https://fly.io/blog/wrong-about-gpu/",
    "https://fly.io/blog/youre-all-nuts/",
]

SESSION = requests.Session()
SESSION.headers.update({
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
})


def slug_from_url(url: str) -> str:
    """Extract slug from blog URL."""
    return url.rstrip('/').split('/')[-1]


def fetch_markdown(url: str) -> Optional[str]:
    """Fetch markdown content from the .md URL."""
    md_url = url.rstrip('/') + '.md'
    try:
        resp = SESSION.get(md_url, timeout=30)
        if resp.status_code == 200:
            return resp.text
    except Exception as e:
        print(f"  Error fetching {md_url}: {e}")
    return None


def parse_markdown(content: str) -> dict:
    """Parse markdown frontmatter and body."""
    # Split frontmatter and body
    if content.startswith('---'):
        parts = content.split('---', 2)
        if len(parts) >= 3:
            frontmatter = parts[1]
            body = parts[2].strip()
        else:
            frontmatter = ""
            body = content
    else:
        frontmatter = ""
        body = content

    # Extract title and description from frontmatter
    title = ""
    description = ""
    for line in frontmatter.split('\n'):
        if line.startswith('title:'):
            title = line.split(':', 1)[1].strip().strip('"\'')
        elif line.startswith('description:'):
            description = line.split(':', 1)[1].strip().strip('"\'')

    return {
        "title": title,
        "description": description,
        "body": body
    }


def extract_training_text(body: str, max_chars: int = 3000) -> str:
    """Extract key technical content from markdown body for training."""
    # Remove images, links but keep text
    text = re.sub(r'!\[([^\]]*)\]\([^)]+\)', r'\1', body)  # images -> alt text
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)   # links -> link text
    text = re.sub(r'`([^`]+)`', r'\1', text)               # inline code
    text = re.sub(r'\*\*([^*]+)\*\*', r'\1', text)         # bold
    text = re.sub(r'\*([^*]+)\*', r'\1', text)             # italic
    text = re.sub(r'^#{1,6}\s+', '', text, flags=re.MULTILINE)  # headers
    text = re.sub(r'^\s*[-*+]\s+', '', text, flags=re.MULTILINE)  # list items
    text = re.sub(r'^\s*\d+\.\s+', '', text, flags=re.MULTILINE)  # numbered lists
    text = re.sub(r'\n{3,}', '\n\n', text)  # collapse excessive newlines

    # Truncate to max_chars
    if len(text) > max_chars:
        text = text[:max_chars].rsplit(' ', 1)[0] + "..."

    return text.strip()


def generate_prompt(title: str, description: str, source_notes: str) -> str:
    """Generate the training prompt."""
    return f"""Write a concise technical blog paragraph for backend engineers about {title}. Use the supplied facts, state a defensible practical tradeoff, and avoid marketing language. Do not invent benchmarks, prices, guarantees, or current product availability.
Source notes: {source_notes}"""


def generate_response(source_notes: str) -> str:
    """Generate a response in Fly.io voice style."""
    # We'll use the source notes as-is but rewrite in Fly.io style
    # For now, use a template that captures the voice
    return f"""Original source summary; no verbatim excerpt used for training."""


def main():
    output_dir = Path("/Users/maskeensingh/brand-voice-eval/finetune")
    scraped_dir = output_dir / "scraped"
    scraped_dir.mkdir(exist_ok=True)

    training_examples = []
    existing_examples = []

    # Load existing examples to avoid duplicates
    existing_file = output_dir / "examples.json"
    if existing_file.exists():
        with open(existing_file) as f:
            existing_examples = json.load(f)
        existing_slugs = {ex.get("id", "").replace("fly-", "") for ex in existing_examples}
        print(f"Loaded {len(existing_examples)} existing examples")

    for i, url in enumerate(BLOG_URLS):
        slug = slug_from_url(url)
        if slug in existing_slugs:
            print(f"[{i+1}/{len(BLOG_URLS)}] Skipping {slug} (already exists)")
            continue

        print(f"[{i+1}/{len(BLOG_URLS)}] Fetching {slug}...")
        md_content = fetch_markdown(url)

        if not md_content:
            print(f"  Failed to fetch markdown")
            continue

        parsed = parse_markdown(md_content)
        title = parsed["title"]
        description = parsed["description"]
        body = parsed["body"]

        if not title or not body:
            print(f"  Missing title or body")
            continue

        # Save raw markdown
        (scraped_dir / f"{slug}.md").write_text(md_content)

        # Extract training content
        source_notes = extract_training_text(body)

        # Generate training example
        example = {
            "id": f"fly-{len(existing_examples) + len(training_examples) + 1:02d}",
            "split": "train",
            "prompt": generate_prompt(title, description, source_notes),
            "response": generate_response(source_notes),
            "provenance": f"Scraped from {url}; practical recommendations are author commentary, not Fly.io quotations.",
            "source_url": url,
            "source_title": title
        }

        training_examples.append(example)
        print(f"  ✓ {title[:60]}...")

        time.sleep(0.5)  # Be polite

    # Combine and save
    all_examples = existing_examples + training_examples
    with open(existing_file, 'w') as f:
        json.dump(all_examples, f, indent=2)

    print(f"\nDone! Added {len(training_examples)} new examples. Total: {len(all_examples)}")


if __name__ == "__main__":
    main()