window.DSL_DATA = {
  "meta": {
    "title": "Document Signal Lab",
    "asOf": "2026-12-16",
    "classification": "Public-data paper research. Not live PnL or investment advice.",
    "repository": "https://github.com/Aayloo/document-signal-lab"
  },
  "sources": {
    "documents": 16,
    "publishers": [
      "Bank of Canada",
      "Board of Governors of the Federal Reserve System",
      "European Central Bank",
      "Reserve Bank of Australia"
    ],
    "pdf": 2,
    "html": 14
  },
  "extraction": {
    "documents": 16,
    "pass": 16,
    "review": 0,
    "html": 14,
    "pdf": 2,
    "total_text_chars": 1112300,
    "total_blocks": 1922,
    "total_headings": 407,
    "minimum_locator_coverage": 1.0
  },
  "evidence": {
    "documents": 16,
    "documents_with_candidates": 16,
    "excerpts": 77,
    "maximum_quote_chars": 359,
    "topics": {
      "horizon": 36,
      "inflation_focus": 37,
      "market_stance": 38,
      "rate_direction": 26,
      "risk_appetite": 7
    },
    "documents_without_candidates": []
  },
  "quality": {
    "summary": {
      "documents": 16,
      "comparisons": 80,
      "agreements": 24,
      "agreement_rate": 0.3,
      "macro_average_field_agreement": 0.3,
      "cohen_kappa": 0.2131,
      "baseline_specific_count": 11,
      "reference_specific_count": 56,
      "error_categories": {
        "abstention_state_mismatch": 6,
        "baseline_abstention_missed_reference_label": 45,
        "conflicting_specific_labels": 5
      }
    },
    "fields": {
      "market_stance": {
        "n": 16,
        "agreement_count": 2,
        "agreement_rate": 0.125,
        "baseline_specific_count": 3,
        "reference_specific_count": 16,
        "both_abstain_count": 0,
        "cohen_kappa": 0.0857,
        "error_categories": {
          "baseline_abstention_missed_reference_label": 13,
          "conflicting_specific_labels": 1
        }
      },
      "inflation_focus": {
        "n": 16,
        "agreement_count": 4,
        "agreement_rate": 0.25,
        "baseline_specific_count": 4,
        "reference_specific_count": 15,
        "both_abstain_count": 1,
        "cohen_kappa": 0.1467,
        "error_categories": {
          "baseline_abstention_missed_reference_label": 11,
          "conflicting_specific_labels": 1
        }
      },
      "rate_direction": {
        "n": 16,
        "agreement_count": 2,
        "agreement_rate": 0.125,
        "baseline_specific_count": 3,
        "reference_specific_count": 15,
        "both_abstain_count": 1,
        "cohen_kappa": 0.0468,
        "error_categories": {
          "baseline_abstention_missed_reference_label": 12,
          "conflicting_specific_labels": 2
        }
      },
      "risk_appetite": {
        "n": 16,
        "agreement_count": 10,
        "agreement_rate": 0.625,
        "baseline_specific_count": 0,
        "reference_specific_count": 0,
        "both_abstain_count": 16,
        "cohen_kappa": 0.0,
        "error_categories": {
          "abstention_state_mismatch": 6
        }
      },
      "horizon": {
        "n": 16,
        "agreement_count": 6,
        "agreement_rate": 0.375,
        "baseline_specific_count": 1,
        "reference_specific_count": 10,
        "both_abstain_count": 6,
        "cohen_kappa": 0.0244,
        "error_categories": {
          "baseline_abstention_missed_reference_label": 9,
          "conflicting_specific_labels": 1
        }
      }
    },
    "confidence": {
      "high": {
        "n": 25,
        "agreement_count": 2,
        "agreement_rate": 0.08,
        "error_categories": {
          "baseline_abstention_missed_reference_label": 20,
          "conflicting_specific_labels": 3
        }
      },
      "medium": {
        "n": 42,
        "agreement_count": 14,
        "agreement_rate": 0.3333,
        "error_categories": {
          "abstention_state_mismatch": 6,
          "baseline_abstention_missed_reference_label": 20,
          "conflicting_specific_labels": 2
        }
      },
      "low": {
        "n": 13,
        "agreement_count": 8,
        "agreement_rate": 0.6154,
        "error_categories": {
          "baseline_abstention_missed_reference_label": 5
        }
      }
    },
    "metricInterpretation": "agreement_with_provisional_agent_assisted_reference_not_human_accuracy",
    "referenceProvenance": {
      "review_mode": "agent_assisted_source_review",
      "human_reviewed": false,
      "baseline_visible": true,
      "independent_of_baseline": false,
      "status": "provisional_reference_complete_pending_independent_human_review"
    }
  },
  "signals": {
    "summary": {
      "rows": 23,
      "rows_with_documents": 23,
      "overlay_eligible_months": 13,
      "maximum_documents_in_window": 4,
      "zero_document_months": 0
    },
    "rows": [
      {
        "decision_date": "2025-01-31",
        "document_count": 2,
        "overlay_eligible": false,
        "fields": {
          "market_stance": {
            "label": "mixed",
            "support_count": 2,
            "coverage": 1.0,
            "dispersion": 0.5,
            "status": "mixed",
            "label_counts": {
              "mixed": 1,
              "risk_on": 1
            }
          },
          "inflation_focus": {
            "label": "mixed",
            "support_count": 2,
            "coverage": 1.0,
            "dispersion": 0.5,
            "status": "mixed",
            "label_counts": {
              "above_target": 1,
              "near_target": 1
            }
          },
          "rate_direction": {
            "label": "mixed",
            "support_count": 2,
            "coverage": 1.0,
            "dispersion": 0.5,
            "status": "mixed",
            "label_counts": {
              "easing": 1,
              "hold": 1
            }
          },
          "risk_appetite": {
            "label": "unclear",
            "support_count": 0,
            "coverage": 0.0,
            "dispersion": 0.0,
            "status": "abstain",
            "label_counts": {
              "not_mentioned": 2
            }
          },
          "horizon": {
            "label": "over_12_months",
            "support_count": 1,
            "coverage": 0.5,
            "dispersion": 0.0,
            "status": "directional",
            "label_counts": {
              "over_12_months": 1,
              "unclear": 1
            }
          }
        }
      },
      {
        "decision_date": "2025-02-28",
        "document_count": 2,
        "overlay_eligible": false,
        "fields": {
          "market_stance": {
            "label": "mixed",
            "support_count": 2,
            "coverage": 1.0,
            "dispersion": 0.5,
            "status": "mixed",
            "label_counts": {
              "mixed": 1,
              "risk_on": 1
            }
          },
          "inflation_focus": {
            "label": "mixed",
            "support_count": 2,
            "coverage": 1.0,
            "dispersion": 0.5,
            "status": "mixed",
            "label_counts": {
              "above_target": 1,
              "near_target": 1
            }
          },
          "rate_direction": {
            "label": "mixed",
            "support_count": 2,
            "coverage": 1.0,
            "dispersion": 0.5,
            "status": "mixed",
            "label_counts": {
              "easing": 1,
              "hold": 1
            }
          },
          "risk_appetite": {
            "label": "unclear",
            "support_count": 0,
            "coverage": 0.0,
            "dispersion": 0.0,
            "status": "abstain",
            "label_counts": {
              "not_mentioned": 2
            }
          },
          "horizon": {
            "label": "over_12_months",
            "support_count": 1,
            "coverage": 0.5,
            "dispersion": 0.0,
            "status": "directional",
            "label_counts": {
              "over_12_months": 1,
              "unclear": 1
            }
          }
        }
      },
      {
        "decision_date": "2025-03-31",
        "document_count": 2,
        "overlay_eligible": false,
        "fields": {
          "market_stance": {
            "label": "mixed",
            "support_count": 2,
            "coverage": 1.0,
            "dispersion": 0.5,
            "status": "mixed",
            "label_counts": {
              "mixed": 1,
              "risk_on": 1
            }
          },
          "inflation_focus": {
            "label": "mixed",
            "support_count": 2,
            "coverage": 1.0,
            "dispersion": 0.5,
            "status": "mixed",
            "label_counts": {
              "above_target": 1,
              "near_target": 1
            }
          },
          "rate_direction": {
            "label": "mixed",
            "support_count": 2,
            "coverage": 1.0,
            "dispersion": 0.5,
            "status": "mixed",
            "label_counts": {
              "easing": 1,
              "hold": 1
            }
          },
          "risk_appetite": {
            "label": "unclear",
            "support_count": 0,
            "coverage": 0.0,
            "dispersion": 0.0,
            "status": "abstain",
            "label_counts": {
              "not_mentioned": 2
            }
          },
          "horizon": {
            "label": "over_12_months",
            "support_count": 1,
            "coverage": 0.5,
            "dispersion": 0.0,
            "status": "directional",
            "label_counts": {
              "over_12_months": 1,
              "unclear": 1
            }
          }
        }
      },
      {
        "decision_date": "2025-04-30",
        "document_count": 3,
        "overlay_eligible": false,
        "fields": {
          "market_stance": {
            "label": "mixed",
            "support_count": 3,
            "coverage": 1.0,
            "dispersion": 0.3333,
            "status": "mixed",
            "label_counts": {
              "mixed": 2,
              "risk_on": 1
            }
          },
          "inflation_focus": {
            "label": "mixed",
            "support_count": 3,
            "coverage": 1.0,
            "dispersion": 0.6667,
            "status": "mixed",
            "label_counts": {
              "above_target": 1,
              "mixed": 1,
              "near_target": 1
            }
          },
          "rate_direction": {
            "label": "mixed",
            "support_count": 3,
            "coverage": 1.0,
            "dispersion": 0.3333,
            "status": "mixed",
            "label_counts": {
              "easing": 1,
              "hold": 2
            }
          },
          "risk_appetite": {
            "label": "unclear",
            "support_count": 0,
            "coverage": 0.0,
            "dispersion": 0.0,
            "status": "abstain",
            "label_counts": {
              "not_mentioned": 3
            }
          },
          "horizon": {
            "label": "over_12_months",
            "support_count": 1,
            "coverage": 0.3333,
            "dispersion": 0.0,
            "status": "directional",
            "label_counts": {
              "over_12_months": 1,
              "unclear": 2
            }
          }
        }
      },
      {
        "decision_date": "2025-05-31",
        "document_count": 2,
        "overlay_eligible": false,
        "fields": {
          "market_stance": {
            "label": "mixed",
            "support_count": 2,
            "coverage": 1.0,
            "dispersion": 0.5,
            "status": "mixed",
            "label_counts": {
              "mixed": 1,
              "risk_off": 1
            }
          },
          "inflation_focus": {
            "label": "mixed",
            "support_count": 1,
            "coverage": 0.5,
            "dispersion": 0.0,
            "status": "mixed",
            "label_counts": {
              "mixed": 1,
              "unclear": 1
            }
          },
          "rate_direction": {
            "label": "mixed",
            "support_count": 2,
            "coverage": 1.0,
            "dispersion": 0.5,
            "status": "mixed",
            "label_counts": {
              "easing": 1,
              "hold": 1
            }
          },
          "risk_appetite": {
            "label": "unclear",
            "support_count": 0,
            "coverage": 0.0,
            "dispersion": 0.0,
            "status": "abstain",
            "label_counts": {
              "not_mentioned": 2
            }
          },
          "horizon": {
            "label": "unclear",
            "support_count": 0,
            "coverage": 0.0,
            "dispersion": 0.0,
            "status": "abstain",
            "label_counts": {
              "unclear": 2
            }
          }
        }
      },
      {
        "decision_date": "2025-06-30",
        "document_count": 3,
        "overlay_eligible": false,
        "fields": {
          "market_stance": {
            "label": "mixed",
            "support_count": 3,
            "coverage": 1.0,
            "dispersion": 0.3333,
            "status": "mixed",
            "label_counts": {
              "mixed": 2,
              "risk_off": 1
            }
          },
          "inflation_focus": {
            "label": "mixed",
            "support_count": 2,
            "coverage": 0.6667,
            "dispersion": 0.5,
            "status": "mixed",
            "label_counts": {
              "above_target": 1,
              "mixed": 1,
              "unclear": 1
            }
          },
          "rate_direction": {
            "label": "mixed",
            "support_count": 3,
            "coverage": 1.0,
            "dispersion": 0.3333,
            "status": "mixed",
            "label_counts": {
              "easing": 1,
              "hold": 2
            }
          },
          "risk_appetite": {
            "label": "unclear",
            "support_count": 0,
            "coverage": 0.0,
            "dispersion": 0.0,
            "status": "abstain",
            "label_counts": {
              "not_mentioned": 3
            }
          },
          "horizon": {
            "label": "3_12_months",
            "support_count": 1,
            "coverage": 0.3333,
            "dispersion": 0.0,
            "status": "directional",
            "label_counts": {
              "3_12_months": 1,
              "unclear": 2
            }
          }
        }
      },
      {
        "decision_date": "2025-07-31",
        "document_count": 4,
        "overlay_eligible": false,
        "fields": {
          "market_stance": {
            "label": "mixed",
            "support_count": 4,
            "coverage": 1.0,
            "dispersion": 0.5,
            "status": "mixed",
            "label_counts": {
              "mixed": 2,
              "neutral": 1,
              "risk_off": 1
            }
          },
          "inflation_focus": {
            "label": "mixed",
            "support_count": 3,
            "coverage": 0.75,
            "dispersion": 0.6667,
            "status": "mixed",
            "label_counts": {
              "above_target": 1,
              "mixed": 1,
              "near_target": 1,
              "unclear": 1
            }
          },
          "rate_direction": {
            "label": "mixed",
            "support_count": 4,
            "coverage": 1.0,
            "dispersion": 0.25,
            "status": "mixed",
            "label_counts": {
              "easing": 1,
              "hold": 3
            }
          },
          "risk_appetite": {
            "label": "unclear",
            "support_count": 0,
            "coverage": 0.0,
            "dispersion": 0.0,
            "status": "abstain",
            "label_counts": {
              "not_mentioned": 4
            }
          },
          "horizon": {
            "label": "mixed",
            "support_count": 2,
            "coverage": 0.5,
            "dispersion": 0.5,
            "status": "mixed",
            "label_counts": {
              "0_3_months": 1,
              "3_12_months": 1,
              "unclear": 2
            }
          }
        }
      },
      {
        "decision_date": "2025-08-31",
        "document_count": 3,
        "overlay_eligible": false,
        "fields": {
          "market_stance": {
            "label": "mixed",
            "support_count": 3,
            "coverage": 1.0,
            "dispersion": 0.6667,
            "status": "mixed",
            "label_counts": {
              "mixed": 1,
              "neutral": 1,
              "risk_off": 1
            }
          },
          "inflation_focus": {
            "label": "mixed",
            "support_count": 2,
            "coverage": 0.6667,
            "dispersion": 0.5,
            "status": "mixed",
            "label_counts": {
              "above_target": 1,
              "near_target": 1,
              "unclear": 1
            }
          },
          "rate_direction": {
            "label": "mixed",
            "support_count": 3,
            "coverage": 1.0,
            "dispersion": 0.3333,
            "status": "mixed",
            "label_counts": {
              "easing": 1,
              "hold": 2
            }
          },
          "risk_appetite": {
            "label": "unclear",
            "support_count": 0,
            "coverage": 0.0,
            "dispersion": 0.0,
            "status": "abstain",
            "label_counts": {
              "not_mentioned": 3
            }
          },
          "horizon": {
            "label": "mixed",
            "support_count": 2,
            "coverage": 0.6667,
            "dispersion": 0.5,
            "status": "mixed",
            "label_counts": {
              "0_3_months": 1,
              "3_12_months": 1,
              "unclear": 1
            }
          }
        }
      },
      {
        "decision_date": "2025-09-30",
        "document_count": 2,
        "overlay_eligible": true,
        "fields": {
          "market_stance": {
            "label": "mixed",
            "support_count": 2,
            "coverage": 1.0,
            "dispersion": 0.5,
            "status": "mixed",
            "label_counts": {
              "mixed": 1,
              "neutral": 1
            }
          },
          "inflation_focus": {
            "label": "mixed",
            "support_count": 2,
            "coverage": 1.0,
            "dispersion": 0.5,
            "status": "mixed",
            "label_counts": {
              "above_target": 1,
              "near_target": 1
            }
          },
          "rate_direction": {
            "label": "hold",
            "support_count": 2,
            "coverage": 1.0,
            "dispersion": 0.0,
            "status": "directional",
            "label_counts": {
              "hold": 2
            }
          },
          "risk_appetite": {
            "label": "unclear",
            "support_count": 0,
            "coverage": 0.0,
            "dispersion": 0.0,
            "status": "abstain",
            "label_counts": {
              "not_mentioned": 2
            }
          },
          "horizon": {
            "label": "mixed",
            "support_count": 2,
            "coverage": 1.0,
            "dispersion": 0.5,
            "status": "mixed",
            "label_counts": {
              "0_3_months": 1,
              "3_12_months": 1
            }
          }
        }
      },
      {
        "decision_date": "2025-10-31",
        "document_count": 3,
        "overlay_eligible": true,
        "fields": {
          "market_stance": {
            "label": "mixed",
            "support_count": 3,
            "coverage": 1.0,
            "dispersion": 0.6667,
            "status": "mixed",
            "label_counts": {
              "mixed": 1,
              "neutral": 1,
              "risk_off": 1
            }
          },
          "inflation_focus": {
            "label": "near_target",
            "support_count": 3,
            "coverage": 1.0,
            "dispersion": 0.0,
            "status": "directional",
            "label_counts": {
              "near_target": 3
            }
          },
          "rate_direction": {
            "label": "mixed",
            "support_count": 3,
            "coverage": 1.0,
            "dispersion": 0.3333,
            "status": "mixed",
            "label_counts": {
              "easing": 1,
              "hold": 2
            }
          },
          "risk_appetite": {
            "label": "unclear",
            "support_count": 0,
            "coverage": 0.0,
            "dispersion": 0.0,
            "status": "abstain",
            "label_counts": {
              "not_mentioned": 3
            }
          },
          "horizon": {
            "label": "mixed",
            "support_count": 3,
            "coverage": 1.0,
            "dispersion": 0.3333,
            "status": "mixed",
            "label_counts": {
              "0_3_months": 2,
              "over_12_months": 1
            }
          }
        }
      },
      {
        "decision_date": "2025-11-30",
        "document_count": 3,
        "overlay_eligible": true,
        "fields": {
          "market_stance": {
            "label": "mixed",
            "support_count": 3,
            "coverage": 1.0,
            "dispersion": 0.3333,
            "status": "mixed",
            "label_counts": {
              "mixed": 1,
              "risk_off": 2
            }
          },
          "inflation_focus": {
            "label": "near_target",
            "support_count": 3,
            "coverage": 1.0,
            "dispersion": 0.0,
            "status": "directional",
            "label_counts": {
              "near_target": 3
            }
          },
          "rate_direction": {
            "label": "mixed",
            "support_count": 3,
            "coverage": 1.0,
            "dispersion": 0.3333,
            "status": "mixed",
            "label_counts": {
              "easing": 2,
              "hold": 1
            }
          },
          "risk_appetite": {
            "label": "unclear",
            "support_count": 0,
            "coverage": 0.0,
            "dispersion": 0.0,
            "status": "abstain",
            "label_counts": {
              "not_mentioned": 3
            }
          },
          "horizon": {
            "label": "mixed",
            "support_count": 2,
            "coverage": 0.6667,
            "dispersion": 0.5,
            "status": "mixed",
            "label_counts": {
              "0_3_months": 1,
              "over_12_months": 1,
              "unclear": 1
            }
          }
        }
      },
      {
        "decision_date": "2025-12-31",
        "document_count": 3,
        "overlay_eligible": true,
        "fields": {
          "market_stance": {
            "label": "mixed",
            "support_count": 3,
            "coverage": 1.0,
            "dispersion": 0.3333,
            "status": "mixed",
            "label_counts": {
              "mixed": 1,
              "risk_off": 2
            }
          },
          "inflation_focus": {
            "label": "near_target",
            "support_count": 3,
            "coverage": 1.0,
            "dispersion": 0.0,
            "status": "directional",
            "label_counts": {
              "near_target": 3
            }
          },
          "rate_direction": {
            "label": "mixed",
            "support_count": 3,
            "coverage": 1.0,
            "dispersion": 0.3333,
            "status": "mixed",
            "label_counts": {
              "easing": 2,
              "hold": 1
            }
          },
          "risk_appetite": {
            "label": "unclear",
            "support_count": 0,
            "coverage": 0.0,
            "dispersion": 0.0,
            "status": "abstain",
            "label_counts": {
              "not_mentioned": 3
            }
          },
          "horizon": {
            "label": "mixed",
            "support_count": 2,
            "coverage": 0.6667,
            "dispersion": 0.5,
            "status": "mixed",
            "label_counts": {
              "0_3_months": 1,
              "over_12_months": 1,
              "unclear": 1
            }
          }
        }
      },
      {
        "decision_date": "2026-01-31",
        "document_count": 2,
        "overlay_eligible": true,
        "fields": {
          "market_stance": {
            "label": "risk_off",
            "support_count": 2,
            "coverage": 1.0,
            "dispersion": 0.0,
            "status": "directional",
            "label_counts": {
              "risk_off": 2
            }
          },
          "inflation_focus": {
            "label": "near_target",
            "support_count": 2,
            "coverage": 1.0,
            "dispersion": 0.0,
            "status": "directional",
            "label_counts": {
              "near_target": 2
            }
          },
          "rate_direction": {
            "label": "easing",
            "support_count": 2,
            "coverage": 1.0,
            "dispersion": 0.0,
            "status": "directional",
            "label_counts": {
              "easing": 2
            }
          },
          "risk_appetite": {
            "label": "unclear",
            "support_count": 0,
            "coverage": 0.0,
            "dispersion": 0.0,
            "status": "abstain",
            "label_counts": {
              "not_mentioned": 2
            }
          },
          "horizon": {
            "label": "over_12_months",
            "support_count": 1,
            "coverage": 0.5,
            "dispersion": 0.0,
            "status": "directional",
            "label_counts": {
              "over_12_months": 1,
              "unclear": 1
            }
          }
        }
      },
      {
        "decision_date": "2026-02-28",
        "document_count": 2,
        "overlay_eligible": false,
        "fields": {
          "market_stance": {
            "label": "mixed",
            "support_count": 2,
            "coverage": 1.0,
            "dispersion": 0.5,
            "status": "mixed",
            "label_counts": {
              "risk_off": 1,
              "risk_on": 1
            }
          },
          "inflation_focus": {
            "label": "mixed",
            "support_count": 2,
            "coverage": 1.0,
            "dispersion": 0.5,
            "status": "mixed",
            "label_counts": {
              "above_target": 1,
              "near_target": 1
            }
          },
          "rate_direction": {
            "label": "mixed",
            "support_count": 2,
            "coverage": 1.0,
            "dispersion": 0.5,
            "status": "mixed",
            "label_counts": {
              "easing": 1,
              "tightening": 1
            }
          },
          "risk_appetite": {
            "label": "unclear",
            "support_count": 0,
            "coverage": 0.0,
            "dispersion": 0.0,
            "status": "abstain",
            "label_counts": {
              "not_mentioned": 2
            }
          },
          "horizon": {
            "label": "3_12_months",
            "support_count": 1,
            "coverage": 0.5,
            "dispersion": 0.0,
            "status": "directional",
            "label_counts": {
              "3_12_months": 1,
              "unclear": 1
            }
          }
        }
      },
      {
        "decision_date": "2026-03-31",
        "document_count": 1,
        "overlay_eligible": false,
        "fields": {
          "market_stance": {
            "label": "risk_on",
            "support_count": 1,
            "coverage": 1.0,
            "dispersion": 0.0,
            "status": "directional",
            "label_counts": {
              "risk_on": 1
            }
          },
          "inflation_focus": {
            "label": "above_target",
            "support_count": 1,
            "coverage": 1.0,
            "dispersion": 0.0,
            "status": "directional",
            "label_counts": {
              "above_target": 1
            }
          },
          "rate_direction": {
            "label": "tightening",
            "support_count": 1,
            "coverage": 1.0,
            "dispersion": 0.0,
            "status": "directional",
            "label_counts": {
              "tightening": 1
            }
          },
          "risk_appetite": {
            "label": "unclear",
            "support_count": 0,
            "coverage": 0.0,
            "dispersion": 0.0,
            "status": "abstain",
            "label_counts": {
              "not_mentioned": 1
            }
          },
          "horizon": {
            "label": "3_12_months",
            "support_count": 1,
            "coverage": 1.0,
            "dispersion": 0.0,
            "status": "directional",
            "label_counts": {
              "3_12_months": 1
            }
          }
        }
      },
      {
        "decision_date": "2026-04-30",
        "document_count": 3,
        "overlay_eligible": true,
        "fields": {
          "market_stance": {
            "label": "mixed",
            "support_count": 3,
            "coverage": 1.0,
            "dispersion": 0.6667,
            "status": "mixed",
            "label_counts": {
              "mixed": 1,
              "risk_off": 1,
              "risk_on": 1
            }
          },
          "inflation_focus": {
            "label": "above_target",
            "support_count": 3,
            "coverage": 1.0,
            "dispersion": 0.0,
            "status": "directional",
            "label_counts": {
              "above_target": 3
            }
          },
          "rate_direction": {
            "label": "mixed",
            "support_count": 3,
            "coverage": 1.0,
            "dispersion": 0.3333,
            "status": "mixed",
            "label_counts": {
              "hold": 2,
              "tightening": 1
            }
          },
          "risk_appetite": {
            "label": "unclear",
            "support_count": 0,
            "coverage": 0.0,
            "dispersion": 0.0,
            "status": "abstain",
            "label_counts": {
              "not_mentioned": 3
            }
          },
          "horizon": {
            "label": "3_12_months",
            "support_count": 2,
            "coverage": 0.6667,
            "dispersion": 0.0,
            "status": "directional",
            "label_counts": {
              "3_12_months": 2,
              "unclear": 1
            }
          }
        }
      },
      {
        "decision_date": "2026-05-31",
        "document_count": 4,
        "overlay_eligible": true,
        "fields": {
          "market_stance": {
            "label": "mixed",
            "support_count": 4,
            "coverage": 1.0,
            "dispersion": 0.5,
            "status": "mixed",
            "label_counts": {
              "mixed": 1,
              "risk_off": 2,
              "risk_on": 1
            }
          },
          "inflation_focus": {
            "label": "above_target",
            "support_count": 4,
            "coverage": 1.0,
            "dispersion": 0.0,
            "status": "directional",
            "label_counts": {
              "above_target": 4
            }
          },
          "rate_direction": {
            "label": "mixed",
            "support_count": 3,
            "coverage": 0.75,
            "dispersion": 0.3333,
            "status": "mixed",
            "label_counts": {
              "hold": 2,
              "tightening": 1,
              "unclear": 1
            }
          },
          "risk_appetite": {
            "label": "unclear",
            "support_count": 0,
            "coverage": 0.0,
            "dispersion": 0.0,
            "status": "abstain",
            "label_counts": {
              "not_mentioned": 4
            }
          },
          "horizon": {
            "label": "3_12_months",
            "support_count": 2,
            "coverage": 0.5,
            "dispersion": 0.0,
            "status": "directional",
            "label_counts": {
              "3_12_months": 2,
              "unclear": 2
            }
          }
        }
      },
      {
        "decision_date": "2026-06-30",
        "document_count": 3,
        "overlay_eligible": true,
        "fields": {
          "market_stance": {
            "label": "mixed",
            "support_count": 3,
            "coverage": 1.0,
            "dispersion": 0.3333,
            "status": "mixed",
            "label_counts": {
              "mixed": 1,
              "risk_off": 2
            }
          },
          "inflation_focus": {
            "label": "above_target",
            "support_count": 3,
            "coverage": 1.0,
            "dispersion": 0.0,
            "status": "directional",
            "label_counts": {
              "above_target": 3
            }
          },
          "rate_direction": {
            "label": "hold",
            "support_count": 2,
            "coverage": 0.6667,
            "dispersion": 0.0,
            "status": "directional",
            "label_counts": {
              "hold": 2,
              "unclear": 1
            }
          },
          "risk_appetite": {
            "label": "unclear",
            "support_count": 0,
            "coverage": 0.0,
            "dispersion": 0.0,
            "status": "abstain",
            "label_counts": {
              "not_mentioned": 3
            }
          },
          "horizon": {
            "label": "3_12_months",
            "support_count": 1,
            "coverage": 0.3333,
            "dispersion": 0.0,
            "status": "directional",
            "label_counts": {
              "3_12_months": 1,
              "unclear": 2
            }
          }
        }
      },
      {
        "decision_date": "2026-07-31",
        "document_count": 4,
        "overlay_eligible": true,
        "fields": {
          "market_stance": {
            "label": "mixed",
            "support_count": 4,
            "coverage": 1.0,
            "dispersion": 0.5,
            "status": "mixed",
            "label_counts": {
              "mixed": 2,
              "risk_off": 2
            }
          },
          "inflation_focus": {
            "label": "above_target",
            "support_count": 4,
            "coverage": 1.0,
            "dispersion": 0.0,
            "status": "directional",
            "label_counts": {
              "above_target": 4
            }
          },
          "rate_direction": {
            "label": "hold",
            "support_count": 3,
            "coverage": 0.75,
            "dispersion": 0.0,
            "status": "directional",
            "label_counts": {
              "hold": 3,
              "unclear": 1
            }
          },
          "risk_appetite": {
            "label": "unclear",
            "support_count": 0,
            "coverage": 0.0,
            "dispersion": 0.0,
            "status": "abstain",
            "label_counts": {
              "not_mentioned": 4
            }
          },
          "horizon": {
            "label": "3_12_months",
            "support_count": 2,
            "coverage": 0.5,
            "dispersion": 0.0,
            "status": "directional",
            "label_counts": {
              "3_12_months": 2,
              "unclear": 2
            }
          }
        }
      },
      {
        "decision_date": "2026-08-31",
        "document_count": 3,
        "overlay_eligible": true,
        "fields": {
          "market_stance": {
            "label": "mixed",
            "support_count": 3,
            "coverage": 1.0,
            "dispersion": 0.3333,
            "status": "mixed",
            "label_counts": {
              "mixed": 1,
              "risk_off": 2
            }
          },
          "inflation_focus": {
            "label": "above_target",
            "support_count": 3,
            "coverage": 1.0,
            "dispersion": 0.0,
            "status": "directional",
            "label_counts": {
              "above_target": 3
            }
          },
          "rate_direction": {
            "label": "hold",
            "support_count": 2,
            "coverage": 0.6667,
            "dispersion": 0.0,
            "status": "directional",
            "label_counts": {
              "hold": 2,
              "unclear": 1
            }
          },
          "risk_appetite": {
            "label": "unclear",
            "support_count": 0,
            "coverage": 0.0,
            "dispersion": 0.0,
            "status": "abstain",
            "label_counts": {
              "not_mentioned": 3
            }
          },
          "horizon": {
            "label": "mixed",
            "support_count": 2,
            "coverage": 0.6667,
            "dispersion": 0.5,
            "status": "mixed",
            "label_counts": {
              "3_12_months": 1,
              "over_12_months": 1,
              "unclear": 1
            }
          }
        }
      },
      {
        "decision_date": "2026-09-30",
        "document_count": 2,
        "overlay_eligible": true,
        "fields": {
          "market_stance": {
            "label": "mixed",
            "support_count": 2,
            "coverage": 1.0,
            "dispersion": 0.5,
            "status": "mixed",
            "label_counts": {
              "mixed": 1,
              "risk_off": 1
            }
          },
          "inflation_focus": {
            "label": "above_target",
            "support_count": 2,
            "coverage": 1.0,
            "dispersion": 0.0,
            "status": "directional",
            "label_counts": {
              "above_target": 2
            }
          },
          "rate_direction": {
            "label": "hold",
            "support_count": 2,
            "coverage": 1.0,
            "dispersion": 0.0,
            "status": "directional",
            "label_counts": {
              "hold": 2
            }
          },
          "risk_appetite": {
            "label": "unclear",
            "support_count": 0,
            "coverage": 0.0,
            "dispersion": 0.0,
            "status": "abstain",
            "label_counts": {
              "not_mentioned": 2
            }
          },
          "horizon": {
            "label": "mixed",
            "support_count": 2,
            "coverage": 1.0,
            "dispersion": 0.5,
            "status": "mixed",
            "label_counts": {
              "3_12_months": 1,
              "over_12_months": 1
            }
          }
        }
      },
      {
        "decision_date": "2026-10-31",
        "document_count": 2,
        "overlay_eligible": true,
        "fields": {
          "market_stance": {
            "label": "mixed",
            "support_count": 2,
            "coverage": 1.0,
            "dispersion": 0.5,
            "status": "mixed",
            "label_counts": {
              "mixed": 1,
              "risk_off": 1
            }
          },
          "inflation_focus": {
            "label": "above_target",
            "support_count": 2,
            "coverage": 1.0,
            "dispersion": 0.0,
            "status": "directional",
            "label_counts": {
              "above_target": 2
            }
          },
          "rate_direction": {
            "label": "hold",
            "support_count": 2,
            "coverage": 1.0,
            "dispersion": 0.0,
            "status": "directional",
            "label_counts": {
              "hold": 2
            }
          },
          "risk_appetite": {
            "label": "unclear",
            "support_count": 0,
            "coverage": 0.0,
            "dispersion": 0.0,
            "status": "abstain",
            "label_counts": {
              "not_mentioned": 2
            }
          },
          "horizon": {
            "label": "mixed",
            "support_count": 2,
            "coverage": 1.0,
            "dispersion": 0.5,
            "status": "mixed",
            "label_counts": {
              "3_12_months": 1,
              "over_12_months": 1
            }
          }
        }
      },
      {
        "decision_date": "2026-11-30",
        "document_count": 2,
        "overlay_eligible": true,
        "fields": {
          "market_stance": {
            "label": "risk_off",
            "support_count": 2,
            "coverage": 1.0,
            "dispersion": 0.0,
            "status": "directional",
            "label_counts": {
              "risk_off": 2
            }
          },
          "inflation_focus": {
            "label": "above_target",
            "support_count": 2,
            "coverage": 1.0,
            "dispersion": 0.0,
            "status": "directional",
            "label_counts": {
              "above_target": 2
            }
          },
          "rate_direction": {
            "label": "mixed",
            "support_count": 2,
            "coverage": 1.0,
            "dispersion": 0.5,
            "status": "mixed",
            "label_counts": {
              "hold": 1,
              "tightening": 1
            }
          },
          "risk_appetite": {
            "label": "unclear",
            "support_count": 0,
            "coverage": 0.0,
            "dispersion": 0.0,
            "status": "abstain",
            "label_counts": {
              "not_mentioned": 2
            }
          },
          "horizon": {
            "label": "mixed",
            "support_count": 2,
            "coverage": 1.0,
            "dispersion": 0.5,
            "status": "mixed",
            "label_counts": {
              "mixed": 1,
              "over_12_months": 1
            }
          }
        }
      }
    ]
  },
  "overlay": {
    "summary": {
      "eligible_months": 13,
      "active_requests": 9,
      "no_change_requests": 4,
      "minimum_active_gross_overlay": 0.03,
      "maximum_active_gross_overlay": 0.04
    },
    "mappingVersion": "signal-asset-map-v1",
    "mappingStatus": "frozen_before_market_results",
    "requests": [
      {
        "decision_date": "2025-09-30",
        "request_status": "no_change",
        "gross_overlay": 0.0,
        "target_gross_bps": 0,
        "field_contributions": [
          {
            "field": "rate_direction",
            "label": "hold",
            "support_count": 2,
            "field_weight": 0.75,
            "horizon_scale": 0.7
          }
        ],
        "asset_deltas": {
          "SPY": 0.0,
          "VEA": 0.0,
          "EEM": 0.0,
          "IEF": 0.0,
          "LQD": 0.0,
          "GLD": 0.0,
          "DBC": 0.0,
          "BIL": 0.0
        },
        "source_document_ids": [
          "FED_MPR_20250620",
          "RBA_MPD_20250708"
        ]
      },
      {
        "decision_date": "2025-10-31",
        "request_status": "no_change",
        "gross_overlay": 0.0,
        "target_gross_bps": 0,
        "field_contributions": [
          {
            "field": "inflation_focus",
            "label": "near_target",
            "support_count": 3,
            "field_weight": 0.75,
            "horizon_scale": 0.7
          }
        ],
        "asset_deltas": {
          "SPY": 0.0,
          "VEA": 0.0,
          "EEM": 0.0,
          "IEF": 0.0,
          "LQD": 0.0,
          "GLD": 0.0,
          "DBC": 0.0,
          "BIL": 0.0
        },
        "source_document_ids": [
          "RBA_MPD_20250708",
          "RBA_MPD_20250930",
          "BOC_MPR_20251029"
        ]
      },
      {
        "decision_date": "2025-11-30",
        "request_status": "no_change",
        "gross_overlay": 0.0,
        "target_gross_bps": 0,
        "field_contributions": [
          {
            "field": "inflation_focus",
            "label": "near_target",
            "support_count": 3,
            "field_weight": 0.75,
            "horizon_scale": 0.7
          }
        ],
        "asset_deltas": {
          "SPY": 0.0,
          "VEA": 0.0,
          "EEM": 0.0,
          "IEF": 0.0,
          "LQD": 0.0,
          "GLD": 0.0,
          "DBC": 0.0,
          "BIL": 0.0
        },
        "source_document_ids": [
          "RBA_MPD_20250930",
          "BOC_MPR_20251029",
          "ECB_FSR_202511"
        ]
      },
      {
        "decision_date": "2025-12-31",
        "request_status": "no_change",
        "gross_overlay": 0.0,
        "target_gross_bps": 0,
        "field_contributions": [
          {
            "field": "inflation_focus",
            "label": "near_target",
            "support_count": 3,
            "field_weight": 0.75,
            "horizon_scale": 0.7
          }
        ],
        "asset_deltas": {
          "SPY": 0.0,
          "VEA": 0.0,
          "EEM": 0.0,
          "IEF": 0.0,
          "LQD": 0.0,
          "GLD": 0.0,
          "DBC": 0.0,
          "BIL": 0.0
        },
        "source_document_ids": [
          "RBA_MPD_20250930",
          "BOC_MPR_20251029",
          "ECB_FSR_202511"
        ]
      },
      {
        "decision_date": "2026-01-31",
        "request_status": "active",
        "gross_overlay": 0.04,
        "target_gross_bps": 400,
        "field_contributions": [
          {
            "field": "market_stance",
            "label": "risk_off",
            "support_count": 2,
            "field_weight": 1.0,
            "horizon_scale": 0.9
          },
          {
            "field": "inflation_focus",
            "label": "near_target",
            "support_count": 2,
            "field_weight": 0.75,
            "horizon_scale": 0.9
          },
          {
            "field": "rate_direction",
            "label": "easing",
            "support_count": 2,
            "field_weight": 0.75,
            "horizon_scale": 0.9
          }
        ],
        "asset_deltas": {
          "SPY": -0.0090909091,
          "VEA": 0.0,
          "EEM": -0.0090909091,
          "IEF": 0.02,
          "LQD": 0.0,
          "GLD": 0.0,
          "DBC": 0.0,
          "BIL": -0.0018181818
        },
        "source_document_ids": [
          "BOC_MPR_20251029",
          "ECB_FSR_202511"
        ]
      },
      {
        "decision_date": "2026-04-30",
        "request_status": "active",
        "gross_overlay": 0.03,
        "target_gross_bps": 300,
        "field_contributions": [
          {
            "field": "inflation_focus",
            "label": "above_target",
            "support_count": 3,
            "field_weight": 0.75,
            "horizon_scale": 1.0
          }
        ],
        "asset_deltas": {
          "SPY": 0.0,
          "VEA": 0.0,
          "EEM": 0.0,
          "IEF": -0.0075,
          "LQD": -0.0075,
          "GLD": 0.0075,
          "DBC": 0.0075,
          "BIL": 0.0
        },
        "source_document_ids": [
          "RBA_MPD_20260203",
          "BOC_MPR_20260429",
          "FED_FOMC_20260429"
        ]
      },
      {
        "decision_date": "2026-05-31",
        "request_status": "active",
        "gross_overlay": 0.03,
        "target_gross_bps": 300,
        "field_contributions": [
          {
            "field": "inflation_focus",
            "label": "above_target",
            "support_count": 4,
            "field_weight": 0.75,
            "horizon_scale": 1.0
          }
        ],
        "asset_deltas": {
          "SPY": 0.0,
          "VEA": 0.0,
          "EEM": 0.0,
          "IEF": -0.0075,
          "LQD": -0.0075,
          "GLD": 0.0075,
          "DBC": 0.0075,
          "BIL": 0.0
        },
        "source_document_ids": [
          "RBA_MPD_20260203",
          "BOC_MPR_20260429",
          "FED_FOMC_20260429",
          "ECB_FSR_202605"
        ]
      },
      {
        "decision_date": "2026-06-30",
        "request_status": "active",
        "gross_overlay": 0.04,
        "target_gross_bps": 400,
        "field_contributions": [
          {
            "field": "inflation_focus",
            "label": "above_target",
            "support_count": 3,
            "field_weight": 0.75,
            "horizon_scale": 1.0
          },
          {
            "field": "rate_direction",
            "label": "hold",
            "support_count": 2,
            "field_weight": 0.75,
            "horizon_scale": 1.0
          }
        ],
        "asset_deltas": {
          "SPY": 0.0,
          "VEA": 0.0,
          "EEM": 0.0,
          "IEF": -0.01,
          "LQD": -0.01,
          "GLD": 0.01,
          "DBC": 0.01,
          "BIL": 0.0
        },
        "source_document_ids": [
          "BOC_MPR_20260429",
          "FED_FOMC_20260429",
          "ECB_FSR_202605"
        ]
      },
      {
        "decision_date": "2026-07-31",
        "request_status": "active",
        "gross_overlay": 0.04,
        "target_gross_bps": 400,
        "field_contributions": [
          {
            "field": "inflation_focus",
            "label": "above_target",
            "support_count": 4,
            "field_weight": 0.75,
            "horizon_scale": 1.0
          },
          {
            "field": "rate_direction",
            "label": "hold",
            "support_count": 3,
            "field_weight": 0.75,
            "horizon_scale": 1.0
          }
        ],
        "asset_deltas": {
          "SPY": 0.0,
          "VEA": 0.0,
          "EEM": 0.0,
          "IEF": -0.01,
          "LQD": -0.01,
          "GLD": 0.01,
          "DBC": 0.01,
          "BIL": 0.0
        },
        "source_document_ids": [
          "BOC_MPR_20260429",
          "FED_FOMC_20260429",
          "ECB_FSR_202605",
          "FED_MPR_20260710"
        ]
      },
      {
        "decision_date": "2026-08-31",
        "request_status": "active",
        "gross_overlay": 0.04,
        "target_gross_bps": 400,
        "field_contributions": [
          {
            "field": "inflation_focus",
            "label": "above_target",
            "support_count": 3,
            "field_weight": 0.75,
            "horizon_scale": 0.7
          },
          {
            "field": "rate_direction",
            "label": "hold",
            "support_count": 2,
            "field_weight": 0.75,
            "horizon_scale": 0.7
          }
        ],
        "asset_deltas": {
          "SPY": 0.0,
          "VEA": 0.0,
          "EEM": 0.0,
          "IEF": -0.01,
          "LQD": -0.01,
          "GLD": 0.01,
          "DBC": 0.01,
          "BIL": 0.0
        },
        "source_document_ids": [
          "ECB_FSR_202605",
          "FED_MPR_20260710",
          "RBA_MPD_20260811"
        ]
      },
      {
        "decision_date": "2026-09-30",
        "request_status": "active",
        "gross_overlay": 0.04,
        "target_gross_bps": 400,
        "field_contributions": [
          {
            "field": "inflation_focus",
            "label": "above_target",
            "support_count": 2,
            "field_weight": 0.75,
            "horizon_scale": 0.7
          },
          {
            "field": "rate_direction",
            "label": "hold",
            "support_count": 2,
            "field_weight": 0.75,
            "horizon_scale": 0.7
          }
        ],
        "asset_deltas": {
          "SPY": 0.0,
          "VEA": 0.0,
          "EEM": 0.0,
          "IEF": -0.01,
          "LQD": -0.01,
          "GLD": 0.01,
          "DBC": 0.01,
          "BIL": 0.0
        },
        "source_document_ids": [
          "FED_MPR_20260710",
          "RBA_MPD_20260811"
        ]
      },
      {
        "decision_date": "2026-10-31",
        "request_status": "active",
        "gross_overlay": 0.04,
        "target_gross_bps": 400,
        "field_contributions": [
          {
            "field": "inflation_focus",
            "label": "above_target",
            "support_count": 2,
            "field_weight": 0.75,
            "horizon_scale": 0.7
          },
          {
            "field": "rate_direction",
            "label": "hold",
            "support_count": 2,
            "field_weight": 0.75,
            "horizon_scale": 0.7
          }
        ],
        "asset_deltas": {
          "SPY": 0.0,
          "VEA": 0.0,
          "EEM": 0.0,
          "IEF": -0.01,
          "LQD": -0.01,
          "GLD": 0.01,
          "DBC": 0.01,
          "BIL": 0.0
        },
        "source_document_ids": [
          "FED_MPR_20260710",
          "RBA_MPD_20260811"
        ]
      },
      {
        "decision_date": "2026-11-30",
        "request_status": "active",
        "gross_overlay": 0.0399999998,
        "target_gross_bps": 400,
        "field_contributions": [
          {
            "field": "market_stance",
            "label": "risk_off",
            "support_count": 2,
            "field_weight": 1.0,
            "horizon_scale": 0.7
          },
          {
            "field": "inflation_focus",
            "label": "above_target",
            "support_count": 2,
            "field_weight": 0.75,
            "horizon_scale": 0.7
          }
        ],
        "asset_deltas": {
          "SPY": -0.0084210526,
          "VEA": 0.0,
          "EEM": -0.0084210526,
          "IEF": 0.0052631579,
          "LQD": -0.0031578947,
          "GLD": 0.0031578947,
          "DBC": 0.0031578947,
          "BIL": 0.0084210526
        },
        "source_document_ids": [
          "RBA_MPD_20260811",
          "ECB_FSR_202611"
        ]
      }
    ]
  },
  "backtest": {
    "evaluation": {
      "start": "2025-10-31",
      "end": "2026-10-31",
      "months": 13,
      "application_timing": "Decision at month-end; resulting weights apply to the following monthly return.",
      "entry_cost_treatment": "Both strategies start at policy weights with zero initial entry cost; subsequent monthly turnover is charged."
    },
    "engine": {
      "resultContract": "cairn-results-v4",
      "costBps": 10.0,
      "l1SaaReproduced": true
    },
    "summary": {
      "eligible_requests": 13,
      "active_requests_in_evaluation": 7,
      "no_change_requests_in_evaluation": 4,
      "active_requests_after_market_data": 2,
      "active_requests_unapplied": [
        "2026-10-31",
        "2026-11-30"
      ]
    },
    "metrics": {
      "L1 SAA": {
        "label": "L1 SAA",
        "start": "2025-10-31",
        "end": "2026-10-31",
        "months": 13,
        "ending_nav": 1.1131,
        "cagr": 0.104,
        "annual_volatility": 0.0793,
        "sharpe": 1.2928,
        "sortino": 2.6902,
        "max_drawdown": -0.0371,
        "average_turnover": 0.0115,
        "total_cost": 0.0001
      },
      "Document Overlay": {
        "label": "Document Overlay",
        "start": "2025-10-31",
        "end": "2026-10-31",
        "months": 13,
        "ending_nav": 1.114,
        "cagr": 0.1048,
        "annual_volatility": 0.0797,
        "sharpe": 1.2947,
        "sortino": 2.6168,
        "max_drawdown": -0.0371,
        "average_turnover": 0.0145,
        "total_cost": 0.0002
      }
    },
    "increments": {
      "cagr": 0.0008,
      "annual_volatility": 0.0004,
      "sharpe": 0.0019,
      "max_drawdown": 0.0,
      "total_cost": 0.0001
    },
    "attribution": {
      "L1 SAA": {
        "gross_contribution": 0.102614,
        "annual_cost": 0.000138,
        "net_arithmetic_return": 0.102476,
        "compounding_residual": 0.001524,
        "reconciled_cagr": 0.104,
        "identity_error": -0.0
      },
      "Document Overlay": {
        "gross_contribution": 0.103394,
        "annual_cost": 0.000174,
        "net_arithmetic_return": 0.10322,
        "compounding_residual": 0.00158,
        "reconciled_cagr": 0.1048,
        "identity_error": 0.0
      }
    },
    "contributionGroups": {
      "L1 SAA": {
        "Equity": 0.070633,
        "Duration & credit": -0.001715,
        "Real assets": 0.029336,
        "Cash": 0.00436
      },
      "Document Overlay": {
        "Equity": 0.070172,
        "Duration & credit": -0.000864,
        "Real assets": 0.029734,
        "Cash": 0.004351
      }
    },
    "monthly": [
      {
        "date": "2025-10-31",
        "baseline_net_return": 0.0146176969,
        "overlay_net_return": 0.0146176969,
        "incremental_return": 0.0,
        "baseline_cost": 0.0,
        "overlay_cost": 0.0,
        "baseline_turnover": 0.0,
        "overlay_turnover": 0.0,
        "active_overlay_applied": false,
        "source_decision_date": null,
        "gross_overlay": 0.0
      },
      {
        "date": "2025-11-30",
        "baseline_net_return": 0.0102433849,
        "overlay_net_return": 0.0102433849,
        "incremental_return": 0.0,
        "baseline_cost": 5.3514e-06,
        "overlay_cost": 5.3514e-06,
        "baseline_turnover": 0.0053514416,
        "overlay_turnover": 0.0053514416,
        "active_overlay_applied": false,
        "source_decision_date": null,
        "gross_overlay": 0.0
      },
      {
        "date": "2025-12-31",
        "baseline_net_return": 0.0057397827,
        "overlay_net_return": 0.0057397827,
        "incremental_return": 0.0,
        "baseline_cost": 4.712e-06,
        "overlay_cost": 4.712e-06,
        "baseline_turnover": 0.004711992,
        "overlay_turnover": 0.004711992,
        "active_overlay_applied": false,
        "source_decision_date": null,
        "gross_overlay": 0.0
      },
      {
        "date": "2026-01-31",
        "baseline_net_return": 0.0374995381,
        "overlay_net_return": 0.0374995381,
        "incremental_return": 0.0,
        "baseline_cost": 5.8317e-06,
        "overlay_cost": 5.8317e-06,
        "baseline_turnover": 0.0058316736,
        "overlay_turnover": 0.0058316736,
        "active_overlay_applied": false,
        "source_decision_date": null,
        "gross_overlay": 0.0
      },
      {
        "date": "2026-02-28",
        "baseline_net_return": 0.0299465186,
        "overlay_net_return": 0.029964578,
        "incremental_return": 1.80593e-05,
        "baseline_cost": 1.83012e-05,
        "overlay_cost": 3.27194e-05,
        "baseline_turnover": 0.018301224,
        "overlay_turnover": 0.0327193812,
        "active_overlay_applied": true,
        "source_decision_date": "2026-01-31",
        "gross_overlay": 0.04
      },
      {
        "date": "2026-03-31",
        "baseline_net_return": -0.0370722017,
        "overlay_net_return": -0.0370885198,
        "incremental_return": -1.63181e-05,
        "baseline_cost": 1.20888e-05,
        "overlay_cost": 2.84069e-05,
        "baseline_turnover": 0.0120887557,
        "overlay_turnover": 0.0284068804,
        "active_overlay_applied": false,
        "source_decision_date": null,
        "gross_overlay": 0.0
      },
      {
        "date": "2026-04-30",
        "baseline_net_return": 0.0437778224,
        "overlay_net_return": 0.0437778224,
        "incremental_return": 0.0,
        "baseline_cost": 2.02834e-05,
        "overlay_cost": 2.02834e-05,
        "baseline_turnover": 0.0202833512,
        "overlay_turnover": 0.0202833512,
        "active_overlay_applied": false,
        "source_decision_date": null,
        "gross_overlay": 0.0
      },
      {
        "date": "2026-05-31",
        "baseline_net_return": 0.0189785444,
        "overlay_net_return": 0.0184089366,
        "incremental_return": -0.0005696078,
        "baseline_cost": 2.40799e-05,
        "overlay_cost": 2.42457e-05,
        "baseline_turnover": 0.0240799197,
        "overlay_turnover": 0.0242457063,
        "active_overlay_applied": true,
        "source_decision_date": "2026-04-30",
        "gross_overlay": 0.03
      },
      {
        "date": "2026-06-30",
        "baseline_net_return": -0.0166787038,
        "overlay_net_return": -0.0183014945,
        "incremental_return": -0.0016227907,
        "baseline_cost": 1.39856e-05,
        "overlay_cost": 1.4217e-05,
        "baseline_turnover": 0.0139855501,
        "overlay_turnover": 0.0142170241,
        "active_overlay_applied": true,
        "source_decision_date": "2026-05-31",
        "gross_overlay": 0.03
      },
      {
        "date": "2026-07-31",
        "baseline_net_return": -0.0065414989,
        "overlay_net_return": -0.0050516519,
        "incremental_return": 0.001489847,
        "baseline_cost": 1.40835e-05,
        "overlay_cost": 2.01907e-05,
        "baseline_turnover": 0.0140834502,
        "overlay_turnover": 0.0201906784,
        "active_overlay_applied": true,
        "source_decision_date": "2026-06-30",
        "gross_overlay": 0.04
      },
      {
        "date": "2026-08-31",
        "baseline_net_return": 0.0269490087,
        "overlay_net_return": 0.0285174813,
        "incremental_return": 0.0015684726,
        "baseline_cost": 9.6429e-06,
        "overlay_cost": 1.01978e-05,
        "baseline_turnover": 0.0096429453,
        "overlay_turnover": 0.010197793,
        "active_overlay_applied": true,
        "source_decision_date": "2026-07-31",
        "gross_overlay": 0.04
      },
      {
        "date": "2026-09-30",
        "baseline_net_return": -0.0197776619,
        "overlay_net_return": -0.0194529651,
        "incremental_return": 0.0003246967,
        "baseline_cost": 1.10189e-05,
        "overlay_cost": 1.14811e-05,
        "baseline_turnover": 0.011018887,
        "overlay_turnover": 0.0114810982,
        "active_overlay_applied": true,
        "source_decision_date": "2026-08-31",
        "gross_overlay": 0.04
      },
      {
        "date": "2026-10-31",
        "baseline_net_return": 0.0033329552,
        "overlay_net_return": 0.0029474711,
        "incremental_return": -0.0003854841,
        "baseline_cost": 1.03774e-05,
        "overlay_cost": 1.07639e-05,
        "baseline_turnover": 0.0103773993,
        "overlay_turnover": 0.0107638745,
        "active_overlay_applied": true,
        "source_decision_date": "2026-09-30",
        "gross_overlay": 0.04
      }
    ],
    "limitations": [
      "Short 13-month window with only seven active overlay applications.",
      "No statistical significance or live-capital claim.",
      "No market impact, taxes, financing, security lending or intraday execution.",
      "Reference labels are provisional and non-independent."
    ]
  }
};
