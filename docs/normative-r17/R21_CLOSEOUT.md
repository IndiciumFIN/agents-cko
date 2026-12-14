# R21 — semantic constraints and interoperability

Private baseline audit: 18 checks passed, 23 cumulative synthetic test methods passed. 154 original fields, 155 with candidate overlay; 44 constraints (29 R11 + 15 R12), 153 objects, 128 relations, 24 predicates (23 stored, REF_FROM derived), 14 modalities and 4,536 layer records. CNS-024 lacked the NODE.id field declaration; candidate overlay links existing fixture nodes.id without rewriting history. Seven candidate atoms and requirements are not the full conformance denominator.

Native execution: JSON Schema Draft 2020-12, RDF/SPARQL query evaluation and original internal XSD positive/negative fixtures. SHACL shape syntax parsed only; pySHACL 0.30.1 unavailable from the configured package index. Official ReqIF/OSCAL schemas not acquired and OCL engine not validated. No full standard conformance asserted. References: https://www.w3.org/TR/shacl/ ; https://pages.nist.gov/OSCAL/learn/concepts/validation/ ; https://www.omg.org/spec/ReqIF/1.2/ ; https://www.omg.org/spec/OCL/2.4 .

Eight new synthetic tests are included in the existing CI discovery path. No external acquisition or publication of restricted corpus. 59 documentary gaps and 1,260 rights decisions without operational authorization remain. HOLD.

Private custody: commit f5b364e05c99bde711757cf98c24d3c49107394c, tag v0.0.0-r21, 230 tracked files.
- agents-cko-normative-R21.bundle SHA-256: 9e0e3a71006dd7dbad5c2f5f2b40dcff7299fc59fd5cf4b58ff88fedfbef2e2f
- agents-cko-normative-R21.zip SHA-256: 42508f5682ec33ddb157b00c60c183b16a2f5fe015109abb6ab7f712abb0abe7
