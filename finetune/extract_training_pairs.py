#!/usr/bin/env python3
"""
Extract actual Fly.io voice paragraphs from scraped blog posts for training.
Use real Fly.io text as training targets (not generated).
"""

import json
import re
from pathlib import Path


def extract_paragraphs(markdown: str, min_len: int = 100, max_len: int = 500) -> list:
    """Extract substantive paragraphs from markdown that sound like Fly.io voice."""
    # Parse frontmatter
    if markdown.startswith('---'):
        parts = markdown.split('---', 2)
        if len(parts) >= 3:
            body = parts[2].strip()
        else:
            body = markdown
    else:
        body = markdown

    # Remove images, code blocks, tables
    body = re.sub(r'!\[([^\]]*)\]\([^)]+\)', '', body)
    body = re.sub(r'```[\s\S]*?```', '', body)
    body = re.sub(r'\|[\s\S]*?\|', '', body)  # tables
    
    # Split into paragraphs
    paragraphs = re.split(r'\n\s*\n', body)
    
    good_paragraphs = []
    for p in paragraphs:
        p = p.strip()
        # Clean up markdown
        p = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', p)  # links
        p = re.sub(r'`([^`]+)`', r'\1', p)  # inline code
        p = re.sub(r'\*\*([^*]+)\*\*', r'\1', p)  # bold
        p = re.sub(r'\*([^*]+)\*', r'\1', p)  # italic
        p = re.sub(r'^#{1,6}\s+', '', p)  # headers
        p = re.sub(r'^\s*[-*+]\s+', '', p)  # list items
        p = re.sub(r'\s+', ' ', p).strip()
        
        # Filter for Fly.io voice characteristics
        if (min_len <= len(p) <= max_len and
            # Has technical substance
            any(kw in p.lower() for kw in ['you', 'we', 'fly', 'machine', 'api', 'server', 'app', 'deploy', 'run', 'build', 'database', 'network', 'proxy', 'vm', 'container', 'sqlite', 'postgres', 'wireguard', 'gpu', 'bandwidth', 'cost', 'price', 'tradeoff', 'prefer', 'should', 'avoid']) and
            # Not just a list or intro
            not p.startswith(('*', '-', '#', '![', '|', 'Let', 'Here', 'Ok,')) and
            # Has opinion/practical advice tone
            any(kw in p.lower() for kw in ['prefer', 'should', 'avoid', 'don\'t', 'doesn\'t', 'won\'t', 'isn\'t', 'is not', 'not a', 'no need', 'unnecessary', 'mistake', 'wrong', 'better', 'easier', 'simpler', 'harder', 'problem', 'solution'])):
            good_paragraphs.append(p)
    
    return good_paragraphs[:3]  # Top 3 per post


def create_training_example(slug: str, title: str, paragraphs: list, source_url: str) -> dict:
    """Create a training example from extracted paragraphs."""
    if not paragraphs:
        return None
    
    # Use the best paragraph as the response
    response = paragraphs[0]
    
    # Create a prompt that would elicit this response
    prompt = f"""Write a concise technical blog paragraph for backend engineers about {title}. Use the supplied facts, state a defensible practical tradeoff, and avoid marketing language. Do not invent benchmarks, prices, guarantees, or current product availability.
Source notes: {title} - {paragraphs[0][:500]}..."""
    
    return {
        "id": f"fly-{slug}",
        "split": "train",
        "prompt": prompt,
        "response": response,
        "provenance": f"Extracted from {source_url}; Fly.io authored content used as training target.",
        "source_url": source_url,
        "source_title": title
    }


def main():
    scraped_dir = Path("/Users/maskeensingh/brand-voice-eval/finetune/scraped")
    examples_file = Path("/Users/maskeensingh/brand-voice-eval/finetune/examples.json")
    
    # Load existing high-quality examples (first 20)
    with open(examples_file) as f:
        all_examples = json.load(f)
    
    # Keep only the original 20 hand-crafted examples
    original_examples = [ex for ex in all_examples if not ex.get('source_url')]
    print(f"Keeping {len(original_examples)} original hand-crafted examples")
    
    # Extract from scraped posts
    new_examples = []
    for md_file in sorted(scraped_dir.glob("*.md")):
        slug = md_file.stem
        content = md_file.read_text()
        
        # Parse title from frontmatter
        title = slug.replace('-', ' ').title()
        if content.startswith('---'):
            parts = content.split('---', 2)
            if len(parts) >= 2:
                fm = parts[1]
                for line in fm.split('\n'):
                    if line.startswith('title:'):
                        title = line.split(':', 1)[1].strip().strip('"\'')
                        break
        
        paragraphs = extract_paragraphs(content)
        if paragraphs:
            source_url = f"https://fly.io/blog/{slug}/"
            example = create_training_example(slug, title, paragraphs, source_url)
            if example:
                new_examples.append(example)
    
    print(f"Extracted {len(new_examples)} new training examples from blog posts")
    
    # Combine
    combined = original_examples + new_examples
    
    # Rebalance splits: 80/10/10
    import random
    random.seed(42)
    random.shuffle(combined)
    
    n = len(combined)
    n_train = int(n * 0.8)
    n_val = int(n * 0.1)
    
    for i, ex in enumerate(combined):
        if i < n_train:
            ex['split'] = 'train'
        elif i < n_train + n_val:
            ex['split'] = 'validation'
        else:
            ex['split'] = 'heldout'
        ex['id'] = f"fly-{i+1:02d}"
    
    # Save
    with open(examples_file, 'w') as f:
        json.dump(combined, f, indent=2)
    
    # Stats
    splits = {}
    for ex in combined:
        s = ex['split']
        splits[s] = splits.get(s, 0) + 1
    
    print(f"Total: {len(combined)}")
    print(f"Splits: {splits}")
    
    # Show a few examples
    for ex in combined[:5]:
        title = ex.get('source_title', ex.get('id', 'original'))
        print(f"\n{ex['id']} ({ex['split']}): {title[:50]}...")
        print(f"  Response: {ex['response'][:100]}...")


if __name__ == "__main__":
    main()