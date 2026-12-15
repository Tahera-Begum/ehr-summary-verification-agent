import React from "react";

function getSectionTone(title) {
  const key = title.toLowerCase();

  if (key.includes("direct answer")) return "primary";
  if (key.includes("supporting evidence")) return "info";
  if (key.includes("relevant clinical context")) return "neutral";
  if (key.includes("missing") || key.includes("unclear")) return "warning";
  if (key.includes("evidence used")) return "evidence";

  return "neutral";
}

function parseSummary(summary) {
  if (!summary || !summary.trim()) return [];

  const normalized = summary.replace(/\r\n/g, "\n").trim();

  const parts = normalized
    .split(/\n(?=##\s)/g)
    .map((block) => block.trim())
    .filter(Boolean);

  return parts.map((block, index) => {
    const lines = block.split("\n");
    const titleLine = lines[0].replace(/^##\s*/, "").trim();
    const bodyLines = lines.slice(1).map((line) => line.trim());

    const items = [];
    let paragraphBuffer = [];

    const flushParagraph = () => {
      if (paragraphBuffer.length) {
        items.push({
          type: "paragraph",
          content: paragraphBuffer.join(" "),
        });
        paragraphBuffer = [];
      }
    };

    bodyLines.forEach((line) => {
      if (!line) {
        flushParagraph();
        return;
      }

      if (line.startsWith("- ")) {
        flushParagraph();
        items.push({
          type: "bullet",
          content: line.replace(/^- /, "").trim(),
        });
      } else {
        paragraphBuffer.push(line);
      }
    });

    flushParagraph();

    return {
      id: `${titleLine}-${index}`,
      title: titleLine,
      tone: getSectionTone(titleLine),
      items,
    };
  });
}

function renderEvidenceChip(text, idx) {
  let cleaned = text
    .replace(/^Evidence ID:\s*/i, "")
    .replace(/^\-\s*/, "")
    .trim();

  return (
    <span key={`${cleaned}-${idx}`} className="summary-evidence-chip">
      {cleaned}
    </span>
  );
}

export default function SummaryOutput({ summary }) {
  if (!summary || !summary.trim()) {
    return (
      <div className="summary-empty-state">
        Generate a summary to see the result here.
      </div>
    );
  }

  const sections = parseSummary(summary);

  return (
    <div className="summary-output">
      {sections.map((section) => (
        <section
          key={section.id}
          className={`summary-section summary-section--${section.tone}`}
        >
          <div className="summary-section-header">
            <h3>{section.title}</h3>
          </div>

          <div className="summary-section-body">
            {section.title.toLowerCase().includes("evidence") ? (
              <div className="summary-evidence-chip-list">
                {section.items.length === 0 && (
                  <p className="summary-muted">No evidence listed.</p>
                )}

                {section.items.map((item, idx) => {
                  if (item.type === "bullet") {
                    return renderEvidenceChip(item.content, idx);
                  }

                  return (
                    <p key={idx} className="summary-paragraph">
                      {item.content}
                    </p>
                  );
                })}
              </div>
            ) : (
              section.items.map((item, idx) => {
                if (item.type === "bullet") {
                  return (
                    <div key={idx} className="summary-bullet-row">
                      <span className="summary-bullet-dot" />
                      <p>{item.content}</p>
                    </div>
                  );
                }

                return (
                  <p key={idx} className="summary-paragraph">
                    {item.content}
                  </p>
                );
              })
            )}
          </div>
        </section>
      ))}
    </div>
  );
}