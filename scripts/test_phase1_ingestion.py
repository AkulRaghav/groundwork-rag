"""Phase 1 Test Script: Verify ingestion pipeline works correctly.

Run from project root:
    python -m scripts.test_phase1_ingestion
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.ingestion.pipeline import run_ingestion_pipeline


def main():
    print("=" * 60)
    print("PHASE 1 TEST: Ingestion Pipeline")
    print("=" * 60)

    # Run the ingestion pipeline
    chunks = run_ingestion_pipeline()

    if not chunks:
        print("\n❌ ERROR: No chunks produced! Check that data/raw/ has documents.")
        return

    print(f"\n✅ Total chunks produced: {len(chunks)}")

    # Show statistics
    sources = set(c.metadata.get("source", "unknown") for c in chunks)
    print(f"📄 Unique sources: {len(sources)}")
    for source in sorted(sources):
        source_chunks = [c for c in chunks if c.metadata.get("source") == source]
        print(f"   - {source}: {len(source_chunks)} chunks")

    # Show sample chunks
    print("\n" + "-" * 60)
    print("SAMPLE CHUNKS (first 3):")
    print("-" * 60)

    for i, chunk in enumerate(chunks[:3]):
        print(f"\n--- Chunk {i} ---")
        print(f"  Source: {chunk.metadata.get('source')}")
        print(f"  Section: {chunk.metadata.get('section_title')}")
        print(f"  Chunk Index: {chunk.metadata.get('chunk_index')}")
        print(f"  Length: {len(chunk.page_content)} chars")
        print(f"  Preview: {chunk.page_content[:150]}...")

    # Verify metadata integrity
    print("\n" + "-" * 60)
    print("METADATA INTEGRITY CHECK:")
    print("-" * 60)

    issues = []
    for i, chunk in enumerate(chunks):
        if "source" not in chunk.metadata:
            issues.append(f"Chunk {i}: missing 'source' metadata")
        if "section_title" not in chunk.metadata:
            issues.append(f"Chunk {i}: missing 'section_title' metadata")
        if "chunk_index" not in chunk.metadata:
            issues.append(f"Chunk {i}: missing 'chunk_index' metadata")
        if not chunk.page_content.strip():
            issues.append(f"Chunk {i}: empty content")

    if issues:
        print(f"⚠️  Found {len(issues)} issues:")
        for issue in issues[:10]:
            print(f"   - {issue}")
    else:
        print(
            "✅ All chunks have required metadata (source, section_title, chunk_index)"
        )
        print("✅ No empty chunks found")

    print("\n" + "=" * 60)
    print("PHASE 1 COMPLETE ✅")
    print("=" * 60)


if __name__ == "__main__":
    main()
