# Third-Party Notices

## ELI5

The `eli5` skill is adapted from:

- Project: [DreambigOu/ELI5](https://github.com/DreambigOu/ELI5)
- Upstream commit: `a766623b062331fdde53467001379b4ddf3acc2f`
- Copyright: Copyright (c) 2026
- License: MIT
- Adaptation: audience tables and workflow rewritten; trigger narrowed and
  factual caveats strengthened. The license text below preserves the pinned
  upstream wording, which does not name a copyright holder.

The upstream license text follows:

```text
MIT License

Copyright (c) 2026

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Brainstorming

`brainstorming/SKILL.md` contains a translated and modified adaptation of
[obra/superpowers](https://github.com/obra/superpowers), compared against
[`skills/brainstorming/SKILL.md` at b55764852ac78870e65c6565fb585b6cd8b3c5c9](https://github.com/obra/superpowers/blob/b55764852ac78870e65c6565fb585b6cd8b3c5c9/skills/brainstorming/SKILL.md).
This is the pinned comparison source, not a claim that the original import
revision has been reconstructed. Changes include Chinese translation, narrower
triggers, explicit write/commit permission, and routing to `plan-plain`.
The upstream MIT notice is retained below.

```text
MIT License

Copyright (c) 2025 Jesse Vincent

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Deep Research

`deep-research/SKILL.md` is a rewritten adaptation of the `deep-research` skill
from [google-gemini/demolab](https://github.com/google-gemini/demolab), compared
against
[`skills/deep-research/SKILL.md` at 199811528de7dab339492ea05036cccbd73e27de](https://github.com/google-gemini/demolab/blob/199811528de7dab339492ea05036cccbd73e27de/skills/deep-research/SKILL.md).
This is the pinned comparison source: that commit introduced the file, and its
blob is identical at that commit and at repository HEAD `6a5e364114af46a31afd64f833a41e3d83271da6`.

- Project: [google-gemini/demolab](https://github.com/google-gemini/demolab)
- Upstream commit: `199811528de7dab339492ea05036cccbd73e27de`
- Copyright: Copyright 2026 Google LLC
- License: Apache-2.0
- Adaptation: restructured into the Jarvis progressive-disclosure shape (Quick
  Reference, When to use, Workflow, Anti-patterns, Checklist); host-specific
  subagent names, the artifact-directory write convention, the "Simplified
  Technical English" requirement, and the `license` / `metadata` frontmatter
  keys removed; the report output contract, primary-source and quote
  discipline and effort ceilings retained. Jarvis defaults to direct research
  and requires explicit authority for optional delegation.

The upstream `SKILL.md` carries no copyright header of its own; its frontmatter
names `Google Gemini` as author, and upstream `CONTRIBUTING.md` states the
project's header convention as `Copyright 2026 Google LLC` with
`SPDX-License-Identifier: Apache-2.0`. The copyright line above follows that
convention and is not a quotation of an upstream header. The upstream
repository ships no `NOTICE` file.

The upstream license text follows:

```text
                                 Apache License
                           Version 2.0, January 2004
                        http://www.apache.org/licenses/

   TERMS AND CONDITIONS FOR USE, REPRODUCTION, AND DISTRIBUTION

   1. Definitions.

      "License" shall mean the terms and conditions for use, reproduction,
      and distribution as defined by Sections 1 through 9 of this document.

      "Licensor" shall mean the copyright owner or entity authorized by
      the copyright owner that is granting the License.

      "Legal Entity" shall mean the union of the acting entity and all
      other entities that control, are controlled by, or are under common
      control with that entity. For the purposes of this definition,
      "control" means (i) the power, direct or indirect, to cause the
      direction or management of such entity, whether by contract or
      otherwise, or (ii) ownership of fifty percent (50%) or more of the
      outstanding shares, or (iii) beneficial ownership of such entity.

      "You" (or "Your") shall mean an individual or Legal Entity
      exercising permissions granted by this License.

      "Source" form shall mean the preferred form for making modifications,
      including but not limited to software source code, documentation
      source, and configuration files.

      "Object" form shall mean any form resulting from mechanical
      transformation or translation of a Source form, including but
      not limited to compiled object code, generated documentation,
      and conversions to other media types.

      "Work" shall mean the work of authorship, whether in Source or
      Object form, made available under the License, as indicated by a
      copyright notice that is included in or attached to the work
      (an example is provided in the Appendix below).

      "Derivative Works" shall mean any work, whether in Source or Object
      form, that is based on (or derived from) the Work and for which the
      editorial revisions, annotations, elaborations, or other modifications
      represent, as a whole, an original work of authorship. For the purposes
      of this License, Derivative Works shall not include works that remain
      separable from, or merely link (or bind by name) to the interfaces of,
      the Work and Derivative Works thereof.

      "Contribution" shall mean any work of authorship, including
      the original version of the Work and any modifications or additions
      to that Work or Derivative Works thereof, that is intentionally
      submitted to Licensor for inclusion in the Work by the copyright owner
      or by an individual or Legal Entity authorized to submit on behalf of
      the copyright owner. For the purposes of this definition, "submitted"
      means any form of electronic, verbal, or written communication sent
      to the Licensor or its representatives, including but not limited to
      communication on electronic mailing lists, source code control systems,
      and issue tracking systems that are managed by, or on behalf of, the
      Licensor for the purpose of discussing and improving the Work, but
      excluding communication that is conspicuously marked or otherwise
      designated in writing by the copyright owner as "Not a Contribution."

      "Contributor" shall mean Licensor and any individual or Legal Entity
      on behalf of whom a Contribution has been received by Licensor and
      subsequently incorporated within the Work.

   2. Grant of Copyright License. Subject to the terms and conditions of
      this License, each Contributor hereby grants to You a perpetual,
      worldwide, non-exclusive, no-charge, royalty-free, irrevocable
      copyright license to reproduce, prepare Derivative Works of,
      publicly display, publicly perform, sublicense, and distribute the
      Work and such Derivative Works in Source or Object form.

   3. Grant of Patent License. Subject to the terms and conditions of
      this License, each Contributor hereby grants to You a perpetual,
      worldwide, non-exclusive, no-charge, royalty-free, irrevocable
      (except as stated in this section) patent license to make, have made,
      use, offer to sell, sell, import, and otherwise transfer the Work,
      where such license applies only to those patent claims licensable
      by such Contributor that are necessarily infringed by their
      Contribution(s) alone or by combination of their Contribution(s)
      with the Work to which such Contribution(s) was submitted. If You
      institute patent litigation against any entity (including a
      cross-claim or counterclaim in a lawsuit) alleging that the Work
      or a Contribution incorporated within the Work constitutes direct
      or contributory patent infringement, then any patent licenses
      granted to You under this License for that Work shall terminate
      as of the date such litigation is filed.

   4. Redistribution. You may reproduce and distribute copies of the
      Work or Derivative Works thereof in any medium, with or without
      modifications, and in Source or Object form, provided that You
      meet the following conditions:

      (a) You must give any other recipients of the Work or
          Derivative Works a copy of this License; and

      (b) You must cause any modified files to carry prominent notices
          stating that You changed the files; and

      (c) You must retain, in the Source form of any Derivative Works
          that You distribute, all copyright, patent, trademark, and
          attribution notices from the Source form of the Work,
          excluding those notices that do not pertain to any part of
          the Derivative Works; and

      (d) If the Work includes a "NOTICE" text file as part of its
          distribution, then any Derivative Works that You distribute must
          include a readable copy of the attribution notices contained
          within such NOTICE file, excluding those notices that do not
          pertain to any part of the Derivative Works, in at least one
          of the following places: within a NOTICE text file distributed
          as part of the Derivative Works; within the Source form or
          documentation, if provided along with the Derivative Works; or,
          within a display generated by the Derivative Works, if and
          wherever such third-party notices normally appear. The contents
          of the NOTICE file are for informational purposes only and
          do not modify the License. You may add Your own attribution
          notices within Derivative Works that You distribute, alongside
          or as an addendum to the NOTICE text from the Work, provided
          that such additional attribution notices cannot be construed
          as modifying the License.

      You may add Your own copyright statement to Your modifications and
      may provide additional or different license terms and conditions
      for use, reproduction, or distribution of Your modifications, or
      for any such Derivative Works as a whole, provided Your use,
      reproduction, and distribution of the Work otherwise complies with
      the conditions stated in this License.

   5. Submission of Contributions. Unless You explicitly state otherwise,
      any Contribution intentionally submitted for inclusion in the Work
      by You to the Licensor shall be under the terms and conditions of
      this License, without any additional terms or conditions.
      Notwithstanding the above, nothing herein shall supersede or modify
      the terms of any separate license agreement you may have executed
      with Licensor regarding such Contributions.

   6. Trademarks. This License does not grant permission to use the trade
      names, trademarks, service marks, or product names of the Licensor,
      except as required for reasonable and customary use in describing the
      origin of the Work and reproducing the content of the NOTICE file.

   7. Disclaimer of Warranty. Unless required by applicable law or
      agreed to in writing, Licensor provides the Work (and each
      Contributor provides its Contributions) on an "AS IS" BASIS,
      WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or
      implied, including, without limitation, any warranties or conditions
      of TITLE, NON-INFRINGEMENT, MERCHANTABILITY, or FITNESS FOR A
      PARTICULAR PURPOSE. You are solely responsible for determining the
      appropriateness of using or redistributing the Work and assume any
      risks associated with Your exercise of permissions under this License.

   8. Limitation of Liability. In no event and under no legal theory,
      whether in tort (including negligence), contract, or otherwise,
      unless required by applicable law (such as deliberate and grossly
      negligent acts) or agreed to in writing, shall any Contributor be
      liable to You for damages, including any direct, indirect, special,
      incidental, or consequential damages of any character arising as a
      result of this License or out of the use or inability to use the
      Work (including but not limited to damages for loss of goodwill,
      work stoppage, computer failure or malfunction, or any and all
      other commercial damages or losses), even if such Contributor
      has been advised of the possibility of such damages.

   9. Accepting Warranty or Additional Liability. While redistributing
      the Work or Derivative Works thereof, You may choose to offer,
      and charge a fee for, acceptance of support, warranty, indemnity,
      or other liability obligations and/or rights consistent with this
      License. However, in accepting such obligations, You may act only
      on Your own behalf and on Your sole responsibility, not on behalf
      of any other Contributor, and only if You agree to indemnify,
      defend, and hold each Contributor harmless for any liability
      incurred by, or claims asserted against, such Contributor by reason
      of your accepting any such warranty or additional liability.

   END OF TERMS AND CONDITIONS

   APPENDIX: How to apply the Apache License to your work.

      To apply the Apache License to your work, attach the following
      boilerplate notice, with the fields enclosed by brackets "[]"
      replaced with your own identifying information. (Don't include
      the brackets!)  The text should be enclosed in the appropriate
      comment syntax for the file format. We also recommend that a
      file or class name and description of purpose be included on the
      same "printed page" as the copyright notice for easier
      identification within third-party archives.

   Copyright [yyyy] [name of copyright owner]

   Licensed under the Apache License, Version 2.0 (the "License");
   you may not use this file except in compliance with the License.
   You may obtain a copy of the License at

       http://www.apache.org/licenses/LICENSE-2.0

   Unless required by applicable law or agreed to in writing, software
   distributed under the License is distributed on an "AS IS" BASIS,
   WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
   See the License for the specific language governing permissions and
   limitations under the License.
```

## Session Handoff

The marker string and the five-section output contract used by the
`session-handoff` skill follow RFC 0002 — HANDOFF.md from
[mohitagw15856/pm-claude-skills](https://github.com/mohitagw15856/pm-claude-skills),
compared against
[`docs/rfcs/0002-agent-handoff-file.md` at 8b9a530b5825ac250c28e9a8f239b3389155a641](https://github.com/mohitagw15856/pm-claude-skills/blob/8b9a530b5825ac250c28e9a8f239b3389155a641/docs/rfcs/0002-agent-handoff-file.md).

- Project: [mohitagw15856/pm-claude-skills](https://github.com/mohitagw15856/pm-claude-skills)
- Upstream commit: `8b9a530b5825ac250c28e9a8f239b3389155a641` (`main`)
- RFC blob SHA: `3f314f5ba925ae9b03f421ae01b669691a2a80e3`
- Copyright: Copyright (c) 2026 Mohit Aggarwal
- License: MIT
- Adopted: the `agent-handoff v1` marker line and its grammar; the five fixed
  headings and their order; empty sections keep their heading; decisions carry
  reasons and rejected alternatives; state is positions and values, never a
  transcript; in-flight items carry a physical next action; roughly 5% of a
  transcript.
- Changed: each handoff defaults to a new `./handoff/<summary>-YYYYMMDD-HHmmss.md` instead of a
  single repo-root `HANDOFF.md`; headings use the bare form named by the RFC's
  contract clause rather than the parenthetical form shown in its example; the
  sensitive-content scan and the `[REDACTED:kind]` placeholders are Jarvis
  additions; the skill is restructured into the Jarvis progressive-disclosure
  shape with the contract moved to `references/`.
- Not copied: no text was taken from upstream `skills/session-handoff/SKILL.md`.
  That same-named skill uses a different output format and is not a source for
  this skill.
- Same-name note: Jarvis's `session-handoff` and the upstream skill of the same
  name are independent works. Installing both packs will shadow one another.

The upstream license text follows:

```text
MIT License

Copyright (c) 2026 Mohit Aggarwal

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## tools/pdf-render

Runtime dependencies are installed separately from npm. See tools/pdf-render/package-lock.json for exact versions and integrity hashes. markdown-it, KaTeX, @mdit/plugin-katex, @mdit/plugin-tex, @mdit/helper, commander, linkify-it, mdurl, punycode.js and uc.micro use MIT. playwright-core uses Apache-2.0, argparse uses PSF-2.0 and entities uses BSD-2-Clause. See installed packages for license texts and font notices.

Additional renderer dependencies installed locally via npm: Mermaid (MIT), highlight.js (BSD-3-Clause), markdown-it-footnote (MIT). Exact versions and transitive licenses are listed in tools/pdf-render/package-lock.json. License texts remain in the respective installed package directories.

The Python PDF path independently retrieves KaTeX and Mermaid from the locked archives for local browser use. Their upstream license files stay with the cache. No compiled libraries or fonts are vendored. Python package versions and hashes are in uv.lock. Playwright supplies its own driver. Refer to installed distribution metadata for individual licenses.
