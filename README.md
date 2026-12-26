# Cellucid library

Gene sets, pathway and transcription-factor networks, ligand and receptor pairs,
cell type models, gene names, gene positions and orthologs for
[Cellucid](https://github.com/theislab/cellucid), each with its licence, its
citation and the script that made it. The web app reads a file from here the
first time a method needs it. The files are plain text, and anyone may use them
under the licence each has.

## What is here

<!-- BEGIN entries (written by scripts/build.py) -->

### Gene sets

| Entry | What it is | Version | Holds | Download | Licence |
| --- | --- | --- | --- | --- | --- |
| `hallmark-human` | Hallmark, human | 2026.2 | 50 sets, 4,384 genes | 21 kB | [CC-BY-4.0](library/hallmark-human/2026.2/LICENSE.txt) |
| `hallmark-mouse` | Hallmark, mouse | 2026.2 | 50 sets, 4,291 genes | 21 kB | [CC-BY-4.0](library/hallmark-mouse/2026.2/LICENSE.txt) |
| `reactome-human` | Reactome, human | 2026.2 | 1,867 sets, 11,490 genes | 221 kB | [CC-BY-4.0](library/reactome-human/2026.2/LICENSE.txt), 2 parts |
| `reactome-mouse` | Reactome, mouse | 2026.2 | 1,350 sets, 9,301 genes | 165 kB | [CC-BY-4.0](library/reactome-mouse/2026.2/LICENSE.txt), 2 parts |
| `wikipathways-human` | WikiPathways, human | 2026.2 | 927 sets, 8,958 genes | 108 kB | [CC-BY-4.0](library/wikipathways-human/2026.2/LICENSE.txt), 2 parts |
| `wikipathways-mouse` | WikiPathways, mouse | 2026.2 | 200 sets, 4,801 genes | 28 kB | [CC-BY-4.0](library/wikipathways-mouse/2026.2/LICENSE.txt), 2 parts |
| `kegg-medicus-human` | KEGG MEDICUS, human | 2026.2 | 790 sets, 3,858 genes | 32 kB | [CC-BY-SA-4.0](library/kegg-medicus-human/2026.2/LICENSE.txt), 3 parts |
| `go-process-human` | GO biological process, human | 2026.2 | 6,905 sets, 17,376 genes | 1.2 MB | [CC-BY-4.0](library/go-process-human/2026.2/LICENSE.txt), 2 parts |
| `go-process-mouse` | GO biological process, mouse | 2026.2 | 7,738 sets, 19,300 genes | 1.5 MB | [CC-BY-4.0](library/go-process-mouse/2026.2/LICENSE.txt), 2 parts |
| `go-function-human` | GO molecular function, human | 2026.2 | 1,918 sets, 16,225 genes | 279 kB | [CC-BY-4.0](library/go-function-human/2026.2/LICENSE.txt), 2 parts |
| `go-function-mouse` | GO molecular function, mouse | 2026.2 | 1,945 sets, 17,602 genes | 288 kB | [CC-BY-4.0](library/go-function-mouse/2026.2/LICENSE.txt), 2 parts |
| `go-component-human` | GO cellular component, human | 2026.2 | 1,094 sets, 14,321 genes | 233 kB | [CC-BY-4.0](library/go-component-human/2026.2/LICENSE.txt), 2 parts |
| `go-component-mouse` | GO cellular component, mouse | 2026.2 | 1,088 sets, 15,022 genes | 255 kB | [CC-BY-4.0](library/go-component-mouse/2026.2/LICENSE.txt), 2 parts |

### Networks

| Entry | What it is | Version | Holds | Download | Licence |
| --- | --- | --- | --- | --- | --- |
| `progeny-human` | PROGENy, human | 2026-12-22 | 14 sources, 17,610 genes, 62,421 edges | 1.4 MB | [Apache-2.0](library/progeny-human/2026-12-22/LICENSE.txt) |
| `progeny-mouse` | PROGENy, mouse | 2026-12-22 | 14 sources, 16,706 genes, 60,721 edges | 1.4 MB | [Apache-2.0](library/progeny-mouse/2026-12-22/LICENSE.txt) |
| `collectri-human` | CollecTRI, human | 2.0 | 1,185 sources, 6,675 genes, 42,990 edges | 155 kB | [CC-BY-4.0](library/collectri-human/2.0/LICENSE.txt), 13 parts |
| `collectri-mouse` | CollecTRI, mouse | 2.0 | 1,165 sources, 6,582 genes, 43,226 edges | 157 kB | [CC-BY-4.0](library/collectri-mouse/2.0/LICENSE.txt), 13 parts |

### Ligand and receptor pairs

| Entry | What it is | Version | Holds | Download | Licence |
| --- | --- | --- | --- | --- | --- |
| `liana-consensus-human` | LIANA consensus, human | 2.1.2 | 4,620 pairs, 1,876 genes, 10,379 members | 16 kB | [GPL-3.0](library/liana-consensus-human/2.1.2/LICENSE.txt), 5 parts |
| `liana-consensus-mouse` | LIANA consensus, mouse | 2.1.2 | 3,989 pairs, 1,615 genes, 9,047 members | 14 kB | [GPL-3.0](library/liana-consensus-mouse/2.1.2/LICENSE.txt), 5 parts |
| `cellphonedb-human` | CellPhoneDB, human | 5.0.0 | 2,506 pairs, 1,253 genes, 7,270 members | 9 kB | [MIT](library/cellphonedb-human/5.0.0/LICENSE.txt) |

### Cell type models

| Entry | What it is | Version | Holds | Download | Licence |
| --- | --- | --- | --- | --- | --- |
| `celltypist-immune-all-low` | Immune_All_Low, human: immune sub-populations combined from 20 tissues of 18 studies | v2 | 98 types, 6,639 genes, 675,608 cells | 2.6 MB | [CC-BY-NC-ND-4.0](library/celltypist-immune-all-low/v2/LICENSE.txt) |
| `celltypist-immune-all-high` | Immune_All_High, human: immune populations combined from 20 tissues of 18 studies | v2 | 32 types, 6,639 genes, 675,608 cells | 926 kB | [CC-BY-NC-ND-4.0](library/celltypist-immune-all-high/v2/LICENSE.txt) |
| `celltypist-adult-covid19-pbmc` | Adult_COVID19_PBMC, human: peripheral blood mononuclear cell types from COVID-19 patients and healthy controls | v1 | 20 types, 3,141 genes, 44,721 cells | 569 kB | [CC-BY-NC-ND-4.0](library/celltypist-adult-covid19-pbmc/v1/LICENSE.txt) |
| `celltypist-adult-cynomolgusmacaque-hippocampus` | Adult_CynomolgusMacaque_Hippocampus, macaque: cell types from the hippocampus of adult cynomolgus monkeys (Macaca fascicularis) | v1 | 34 types, 3,506 genes, 207,785 cells | 530 kB | [CC-BY-NC-ND-4.0](library/celltypist-adult-cynomolgusmacaque-hippocampus/v1/LICENSE.txt) |
| `celltypist-adult-human-mtg` | Adult_Human_MTG, human: cell types and subtypes (10x-based) from the adult human middle temporal gyrus | v1 | 127 types, 5,251 genes, 137,303 cells | 2.7 MB | [CC-BY-NC-ND-4.0](library/celltypist-adult-human-mtg/v1/LICENSE.txt) |
| `celltypist-adult-human-pancreaticislet` | Adult_Human_PancreaticIslet, human: cell types from pancreatic islets of healthy adult humans | v1 | 12 types, 1,937 genes, 26,474 cells | 227 kB | [CC-BY-NC-ND-4.0](library/celltypist-adult-human-pancreaticislet/v1/LICENSE.txt) |
| `celltypist-adult-human-prefrontalcortex` | Adult_Human_PrefrontalCortex, human: cell types and subtypes from the adult human dorsolateral prefrontal cortex | v1 | 113 types, 4,304 genes, 172,120 cells | 1.9 MB | [CC-BY-NC-ND-4.0](library/celltypist-adult-human-prefrontalcortex/v1/LICENSE.txt) |
| `celltypist-adult-human-skin` | Adult_Human_Skin, human: cell types from human healthy adult skin | v1 | 34 types, 3,295 genes, 195,739 cells | 497 kB | [CC-BY-NC-ND-4.0](library/celltypist-adult-human-skin/v1/LICENSE.txt) |
| `celltypist-adult-human-vascular` | Adult_Human_Vascular, human: vascular populations combined from multiple adult human organs | v1 | 42 types, 3,521 genes, 66,623 cells | 1.3 MB | [CC-BY-NC-ND-4.0](library/celltypist-adult-human-vascular/v1/LICENSE.txt) |
| `celltypist-adult-mouse-gut` | Adult_Mouse_Gut, mouse: cell types in the adult mouse gut combined from eight datasets | v2 | 126 types, 8,258 genes, 171,271 cells | 4.1 MB | [CC-BY-NC-ND-4.0](library/celltypist-adult-mouse-gut/v2/LICENSE.txt) |
| `celltypist-adult-mouse-olfactorybulb` | Adult_Mouse_OlfactoryBulb, mouse: cell types from the olfactory bulb of adult mice | v1 | 40 types, 4,810 genes, 50,671 cells | 842 kB | [CC-BY-NC-ND-4.0](library/celltypist-adult-mouse-olfactorybulb/v1/LICENSE.txt) |
| `celltypist-adult-pig-hippocampus` | Adult_Pig_Hippocampus, pig: cell types from the adult pig hippocampus | v1 | 13 types, 2,576 genes, 36,851 cells | 322 kB | [CC-BY-NC-ND-4.0](library/celltypist-adult-pig-hippocampus/v1/LICENSE.txt) |
| `celltypist-adult-rhesusmacaque-hippocampus` | Adult_RhesusMacaque_Hippocampus, macaque: cell types from the hippocampus of adult rhesus monkeys (Macaca mulatta) | v1 | 14 types, 2,445 genes, 36,107 cells | 325 kB | [CC-BY-NC-ND-4.0](library/celltypist-adult-rhesusmacaque-hippocampus/v1/LICENSE.txt) |
| `celltypist-adult-chspcs-illumina` | Adult_cHSPCs_Illumina, human: human circulating hematopoietic stem and progenitor cell types in aging, cytopenia, and myelodysplastic syndrome (Illumina) | v1 | 20 types, 2,326 genes, 495,763 cells | 228 kB | [CC-BY-NC-ND-4.0](library/celltypist-adult-chspcs-illumina/v1/LICENSE.txt) |
| `celltypist-adult-chspcs-ultima` | Adult_cHSPCs_Ultima, human: human circulating hematopoietic stem and progenitor cell types in aging, cytopenia, and myelodysplastic syndrome (Ultima) | v1 | 20 types, 2,404 genes, 516,121 cells | 235 kB | [CC-BY-NC-ND-4.0](library/celltypist-adult-chspcs-ultima/v1/LICENSE.txt) |
| `celltypist-autopsy-covid19-lung` | Autopsy_COVID19_Lung, human: cell types from the lungs of 16 SARS-CoV-2 infected COVID-19 autopsy adult donors | v1 | 34 types, 3,725 genes, 94,200 cells | 566 kB | [CC-BY-NC-ND-4.0](library/celltypist-autopsy-covid19-lung/v1/LICENSE.txt) |
| `celltypist-covid19-humanchallenge-blood` | COVID19_HumanChallenge_Blood, human: detailed blood cell states from 16 individuals after being challenged with SARS-CoV-2 | v1 | 83 types, 4,310 genes, 371,892 cells | 1.5 MB | [CC-BY-NC-ND-4.0](library/celltypist-covid19-humanchallenge-blood/v1/LICENSE.txt) |
| `celltypist-covid19-immune-landscape` | COVID19_Immune_Landscape, human: immune subtypes from lung and blood of COVID-19 patients and healthy controls | v1 | 64 types, 3,036 genes, 619,658 cells | 801 kB | [CC-BY-NC-ND-4.0](library/celltypist-covid19-immune-landscape/v1/LICENSE.txt) |
| `celltypist-cells-adult-breast` | Cells_Adult_Breast, human: cell types from the adult human breast | v1 | 58 types, 4,038 genes, 714,331 cells | 959 kB | [CC-BY-NC-ND-4.0](library/celltypist-cells-adult-breast/v1/LICENSE.txt) |
| `celltypist-cells-fetal-lung` | Cells_Fetal_Lung, human: cell types from human embryonic and fetal lungs | v2 | 144 types, 10,240 genes, 71,752 cells | 5.8 MB | [CC-BY-NC-ND-4.0](library/celltypist-cells-fetal-lung/v2/LICENSE.txt) |
| `celltypist-cells-human-tonsil` | Cells_Human_Tonsil, human: tonsillar cell types from humans (3-65 years) | v1 | 117 types, 5,005 genes, 262,966 cells | 4.8 MB | [CC-BY-NC-ND-4.0](library/celltypist-cells-human-tonsil/v1/LICENSE.txt) |
| `celltypist-cells-intestinal-tract` | Cells_Intestinal_Tract, human: intestinal cells from fetal, pediatric (healthy and Crohn's disease) and adult human gut | v1 | 134 types, 6,712 genes, 428,469 cells | 3.6 MB | [CC-BY-NC-ND-4.0](library/celltypist-cells-intestinal-tract/v1/LICENSE.txt) |
| `celltypist-cells-lung-airway` | Cells_Lung_Airway, human: cell populations from scRNA-seq of five locations of the human lungs and airways | v4 | 78 types, 5,112 genes, 129,340 cells | 1.6 MB | [CC-BY-NC-ND-4.0](library/celltypist-cells-lung-airway/v4/LICENSE.txt) |
| `celltypist-developing-human-brain` | Developing_Human_Brain, human: cell types from the first-trimester developing human brain | v1 | 129 types, 1,000 genes, 637,653 cells | 505 kB | [CC-BY-NC-ND-4.0](library/celltypist-developing-human-brain/v1/LICENSE.txt) |
| `celltypist-developing-human-gonads` | Developing_Human_Gonads, human: cell types of human gonadal and adjacent extragonadal tissue from the first and second trimesters of gestation | v1 | 53 types, 3,817 genes, 362,591 cells | 843 kB | [CC-BY-NC-ND-4.0](library/celltypist-developing-human-gonads/v1/LICENSE.txt) |
| `celltypist-developing-human-hippocampus` | Developing_Human_Hippocampus, human: cell types from the developing human hippocampus | v1 | 15 types, 2,670 genes, 30,940 cells | 377 kB | [CC-BY-NC-ND-4.0](library/celltypist-developing-human-hippocampus/v1/LICENSE.txt) |
| `celltypist-developing-human-organs` | Developing_Human_Organs, human: cell types of five endoderm-derived organs in developing humans from 7–21 post-conception weeks | v1 | 27 types, 3,451 genes, 155,232 cells | 430 kB | [CC-BY-NC-ND-4.0](library/celltypist-developing-human-organs/v1/LICENSE.txt) |
| `celltypist-developing-human-thymus` | Developing_Human_Thymus, human: cell populations in embryonic, fetal, pediatric, and adult stages of the human thymus | v1 | 55 types, 4,930 genes, 255,901 cells | 2.3 MB | [CC-BY-NC-ND-4.0](library/celltypist-developing-human-thymus/v1/LICENSE.txt) |
| `celltypist-developing-mouse-brain` | Developing_Mouse_Brain, mouse: cell types from the embryonic mouse brain between gastrulation and birth | v1 | 174 types, 7,416 genes, 292,495 cells | 5.1 MB | [CC-BY-NC-ND-4.0](library/celltypist-developing-mouse-brain/v1/LICENSE.txt) |
| `celltypist-developing-mouse-hippocampus` | Developing_Mouse_Hippocampus, mouse: cell types from the mouse hippocampus at postnatal day 7 | v1 | 11 types, 2,666 genes, 6,892 cells | 290 kB | [CC-BY-NC-ND-4.0](library/celltypist-developing-mouse-hippocampus/v1/LICENSE.txt) |
| `celltypist-fetal-human-adrenalglands` | Fetal_Human_AdrenalGlands, human: cell types of human fetal adrenal glands from 8 to 14 post-conceptional weeks | v1 | 9 types, 1,875 genes, 49,209 cells | 173 kB | [CC-BY-NC-ND-4.0](library/celltypist-fetal-human-adrenalglands/v1/LICENSE.txt) |
| `celltypist-fetal-human-pancreas` | Fetal_Human_Pancreas, human: pancreatic cell types from human embryos at 9-19 weeks post conception | v1 | 19 types, 4,712 genes, 4,041 cells | 816 kB | [CC-BY-NC-ND-4.0](library/celltypist-fetal-human-pancreas/v1/LICENSE.txt) |
| `celltypist-fetal-human-pituitary` | Fetal_Human_Pituitary, human: cell types of human fetal pituitaries from 7 to 25 weeks postfertilization | v1 | 14 types, 3,613 genes, 4,113 cells | 478 kB | [CC-BY-NC-ND-4.0](library/celltypist-fetal-human-pituitary/v1/LICENSE.txt) |
| `celltypist-fetal-human-retina` | Fetal_Human_Retina, human: cell types from human fetal neural retina and retinal pigment epithelium | v1 | 25 types, 5,482 genes, 2,134 cells | 1.2 MB | [CC-BY-NC-ND-4.0](library/celltypist-fetal-human-retina/v1/LICENSE.txt) |
| `celltypist-fetal-human-skin` | Fetal_Human_Skin, human: cell types from developing human fetal skin | v1 | 14 types, 2,611 genes, 44,298 cells | 347 kB | [CC-BY-NC-ND-4.0](library/celltypist-fetal-human-skin/v1/LICENSE.txt) |
| `celltypist-healthy-adult-heart` | Healthy_Adult_Heart, human: cell types from eight anatomical regions of the healthy adult human heart | v1 | 75 types, 3,874 genes, 690,558 cells | 1.2 MB | [CC-BY-NC-ND-4.0](library/celltypist-healthy-adult-heart/v1/LICENSE.txt) |
| `celltypist-healthy-covid19-pbmc` | Healthy_COVID19_PBMC, human: peripheral blood mononuclear cell types from healthy and COVID-19 individuals | v1 | 51 types, 3,443 genes, 647,366 cells | 740 kB | [CC-BY-NC-ND-4.0](library/celltypist-healthy-covid19-pbmc/v1/LICENSE.txt) |
| `celltypist-healthy-human-liver` | Healthy_Human_Liver, human: cell types from scRNA-seq and snRNA-seq of the adult human liver | v1 | 17 types, 2,691 genes, 167,598 cells | 229 kB | [CC-BY-NC-ND-4.0](library/celltypist-healthy-human-liver/v1/LICENSE.txt) |
| `celltypist-healthy-mouse-liver` | Healthy_Mouse_Liver, mouse: cell types from scRNA-seq and snRNA-seq of the healthy murine liver | v1 | 17 types, 1,988 genes, 148,715 cells | 313 kB | [CC-BY-NC-ND-4.0](library/celltypist-healthy-mouse-liver/v1/LICENSE.txt) |
| `celltypist-human-adultaged-hippocampus` | Human_AdultAged_Hippocampus, human: cell types from the hippocampus of adult and aged humans | v1 | 15 types, 2,501 genes, 45,858 cells | 351 kB | [CC-BY-NC-ND-4.0](library/celltypist-human-adultaged-hippocampus/v1/LICENSE.txt) |
| `celltypist-human-colorectal-cancer` | Human_Colorectal_Cancer, human: cell types of colon tissues from patients with colorectal cancer | v1 | 36 types, 4,301 genes, 63,689 cells | 678 kB | [CC-BY-NC-ND-4.0](library/celltypist-human-colorectal-cancer/v1/LICENSE.txt) |
| `celltypist-human-developmental-retina` | Human_Developmental_Retina, human: cell types from human fetal retina | v1 | 16 types, 2,243 genes, 36,966 cells | 334 kB | [CC-BY-NC-ND-4.0](library/celltypist-human-developmental-retina/v1/LICENSE.txt) |
| `celltypist-human-embryonic-yolksac` | Human_Embryonic_YolkSac, human: cell types of the human yolk sac from 4-8 post-conception weeks | v1 | 49 types, 4,142 genes, 169,494 cells | 856 kB | [CC-BY-NC-ND-4.0](library/celltypist-human-embryonic-yolksac/v1/LICENSE.txt) |
| `celltypist-human-endometrium-atlas` | Human_Endometrium_Atlas, human: endometrial cell types integrated from seven datasets across the menstrual cycle | v1 | 36 types, 3,736 genes, 313,527 cells | 584 kB | [CC-BY-NC-ND-4.0](library/celltypist-human-endometrium-atlas/v1/LICENSE.txt) |
| `celltypist-human-ipf-lung` | Human_IPF_Lung, human: cell types from idiopathic pulmonary fibrosis, chronic obstructive pulmonary disease, and healthy lungs of adult humans | v1 | 38 types, 4,182 genes, 307,650 cells | 690 kB | [CC-BY-NC-ND-4.0](library/celltypist-human-ipf-lung/v1/LICENSE.txt) |
| `celltypist-human-longitudinal-hippocampus` | Human_Longitudinal_Hippocampus, human: cell types from the adult human anterior and posterior hippocampus | v1 | 24 types, 2,684 genes, 129,905 cells | 307 kB | [CC-BY-NC-ND-4.0](library/celltypist-human-longitudinal-hippocampus/v1/LICENSE.txt) |
| `celltypist-human-lung-atlas` | Human_Lung_Atlas, human: integrated Human Lung Cell Atlas (HLCA) combining multiple datasets of the healthy respiratory system | v2 | 61 types, 5,017 genes, 584,944 cells | 1.2 MB | [CC-BY-NC-ND-4.0](library/celltypist-human-lung-atlas/v2/LICENSE.txt) |
| `celltypist-human-pf-lung` | Human_PF_Lung, human: cell types from different forms of pulmonary fibrosis lungs of adult humans | v1 | 31 types, 3,909 genes, 114,396 cells | 541 kB | [CC-BY-NC-ND-4.0](library/celltypist-human-pf-lung/v1/LICENSE.txt) |
| `celltypist-human-placenta-decidua` | Human_Placenta_Decidua, human: cell types from first-trimester human placentas with matched maternal blood and decidua | v1 | 32 types, 4,251 genes, 70,325 cells | 605 kB | [CC-BY-NC-ND-4.0](library/celltypist-human-placenta-decidua/v1/LICENSE.txt) |
| `celltypist-lethal-covid19-lung` | Lethal_COVID19_Lung, human: cell types from the lungs of individuals who died of COVID-19 and control individuals | v1 | 41 types, 3,910 genes, 116,313 cells | 706 kB | [CC-BY-NC-ND-4.0](library/celltypist-lethal-covid19-lung/v1/LICENSE.txt) |
| `celltypist-mouse-dendritic-subtypes` | Mouse_Dendritic_Subtypes, mouse: dendritic cell subtypes integrated from 9 datasets across murine spleen, bone marrow, blood, and lung tissue | v1 | 10 types, 2,787 genes, 32,176 cells | 279 kB | [CC-BY-NC-ND-4.0](library/celltypist-mouse-dendritic-subtypes/v1/LICENSE.txt) |
| `celltypist-mouse-dentate-gyrus` | Mouse_Dentate_Gyrus, mouse: cell types from the dentate gyrus in perinatal, juvenile, and adult mice | v1 | 24 types, 4,108 genes, 24,185 cells | 873 kB | [CC-BY-NC-ND-4.0](library/celltypist-mouse-dentate-gyrus/v1/LICENSE.txt) |
| `celltypist-mouse-isocortex-hippocampus` | Mouse_Isocortex_Hippocampus, mouse: cell types from the adult mouse isocortex (neocortex) and hippocampal formation | v1 | 42 types, 3,383 genes, 755,491 cells | 595 kB | [CC-BY-NC-ND-4.0](library/celltypist-mouse-isocortex-hippocampus/v1/LICENSE.txt) |
| `celltypist-mouse-postnatal-dentategyrus` | Mouse_Postnatal_DentateGyrus, mouse: cell types from the mouse dentate gyrus in postnatal days 12-35 | v1 | 22 types, 4,995 genes, 5,454 cells | 980 kB | [CC-BY-NC-ND-4.0](library/celltypist-mouse-postnatal-dentategyrus/v1/LICENSE.txt) |
| `celltypist-mouse-whole-brain` | Mouse_Whole_Brain, mouse: cell types from the whole adult mouse brain | v1 | 334 types, 5,596 genes, 652,243 cells | 7.0 MB | [CC-BY-NC-ND-4.0](library/celltypist-mouse-whole-brain/v1/LICENSE.txt) |
| `celltypist-nuclei-human-innerear` | Nuclei_Human_InnerEar, human: cell types from human inner ear at fetal age weeks 7.5 and 9.2 as well as adult | v1 | 18 types, 3,609 genes, 15,399 cells | 593 kB | [CC-BY-NC-ND-4.0](library/celltypist-nuclei-human-innerear/v1/LICENSE.txt) |
| `celltypist-nuclei-lung-airway` | Nuclei_Lung_Airway, human: cell populations from snRNA-seq of five locations of the human lungs and airways | v4 | 78 types, 5,883 genes, 63,768 cells | 1.9 MB | [CC-BY-NC-ND-4.0](library/celltypist-nuclei-lung-airway/v4/LICENSE.txt) |
| `celltypist-paediatricadult-covid19-airway` | PaediatricAdult_COVID19_Airway, human: cell types in the airway of paediatric and adult patients with COVID-19 and healthy controls | v1 | 59 types, 3,667 genes, 236,977 cells | 903 kB | [CC-BY-NC-ND-4.0](library/celltypist-paediatricadult-covid19-airway/v1/LICENSE.txt) |
| `celltypist-paediatricadult-covid19-pbmc` | PaediatricAdult_COVID19_PBMC, human: peripheral blood mononuclear cell types of paediatric and adult patients with COVID-19 and healthy controls | v1 | 42 types, 2,298 genes, 422,220 cells | 416 kB | [CC-BY-NC-ND-4.0](library/celltypist-paediatricadult-covid19-pbmc/v1/LICENSE.txt) |
| `celltypist-pan-fetal-human` | Pan_Fetal_Human, human: stromal and immune populations from the human fetus | v2 | 138 types, 7,204 genes, 908,178 cells | 3.8 MB | [CC-BY-NC-ND-4.0](library/celltypist-pan-fetal-human/v2/LICENSE.txt) |
| `celltypist-thymus-allograft-pbmc` | Thymus_Allograft_PBMC, human: cell types from cultured, transplanted and control thymus tissue, patient-derived longitudinal PBMC, and control PBMC | v1 | 82 types, 4,384 genes, 1,059,138 cells | 3.0 MB | [CC-BY-NC-ND-4.0](library/celltypist-thymus-allograft-pbmc/v1/LICENSE.txt) |
| `ihbca-reed` | iHBCA breast (Reed), human: cell types of the adult human breast as Reed et al. name them, from the integrated Human Breast Cell Atlas | 2024-03-28 | 44 types, 4,388 genes, 67,964 cells | 837 kB | [CC-BY-4.0](library/ihbca-reed/2024-03-28/LICENSE.txt) |
| `ihbca-kumar` | iHBCA breast (Kumar), human: cell types of the adult human breast as Kumar et al. name them, from the integrated Human Breast Cell Atlas | 2024-03-28 | 58 types, 4,713 genes, 87,371 cells | 1.2 MB | [CC-BY-4.0](library/ihbca-kumar/2024-03-28/LICENSE.txt) |
| `ihbca-gray` | iHBCA breast (Gray), human: cell types of the adult human breast as Gray et al. name them, from the integrated Human Breast Cell Atlas | 2024-03-28 | 20 types, 3,206 genes, 23,078 cells | 580 kB | [CC-BY-4.0](library/ihbca-gray/2024-03-28/LICENSE.txt) |
| `ihbca-nee` | iHBCA breast (Nee), human: cell types of the adult human breast as Nee et al. name them, from the integrated Human Breast Cell Atlas | 2024-03-28 | 12 types, 2,141 genes, 22,767 cells | 250 kB | [CC-BY-4.0](library/ihbca-nee/2024-03-28/LICENSE.txt) |
| `ihbca-murrow` | iHBCA breast (Murrow), human: cell types of the adult human breast as Murrow et al. name them, from the integrated Human Breast Cell Atlas | 2024-03-28 | 9 types, 2,042 genes, 15,053 cells | 189 kB | [CC-BY-4.0](library/ihbca-murrow/2024-03-28/LICENSE.txt) |
| `ihbca-twigger` | iHBCA breast (Twigger), human: cell types of the adult human breast as Twigger et al. name them, from the integrated Human Breast Cell Atlas | 2024-03-28 | 9 types, 2,112 genes, 18,000 cells | 196 kB | [CC-BY-4.0](library/ihbca-twigger/2024-03-28/LICENSE.txt) |
| `ihbca-pal` | iHBCA breast (Pal), human: cell types of the adult human breast as Pal et al. name them, from the integrated Human Breast Cell Atlas | 2024-03-28 | 6 types, 1,396 genes, 10,817 cells | 96 kB | [CC-BY-4.0](library/ihbca-pal/2024-03-28/LICENSE.txt) |
| `bts-developing-brain` | BTS developing brain, human: the 41 clusters of the developing human brain, called C0 to C40: their paper says what each is | 1.0.1 | 41 types, 1,650 genes, 393,060 cells | 298 kB | [CC-BY-4.0](library/bts-developing-brain/1.0.1/LICENSE.txt) |
| `maer-alveoli` | Alveolar epithelium (MAER), mouse: epithelial cells of the mouse lung's alveoli, from type 2 to type 1 cells and between | 2026-11-09 | 8 types, 1,540 genes, 30,039 cells | 130 kB | [CC-BY-4.0](library/maer-alveoli/2026-11-09/LICENSE.txt) |

### Gene names

| Entry | What it is | Version | Holds | Download | Licence |
| --- | --- | --- | --- | --- | --- |
| `gene-names-human` | Gene names, human | 2026-12-01 | 49,573 genes, 14,530 former | 393 kB | [CC0-1.0](library/gene-names-human/2026-12-01/LICENSE.txt), 2 parts |
| `gene-names-mouse` | Gene names, mouse | 2026-12-21 | 78,239 genes, 51,645 former | 728 kB | [CC-BY-4.0](library/gene-names-mouse/2026-12-21/LICENSE.txt), 2 parts |

### Common names of genes

| Entry | What it is | Version | Holds | Download | Licence |
| --- | --- | --- | --- | --- | --- |
| `gene-aliases-human` | Common names of genes, human | 2026-12-01 | 27,595 genes, 68,099 aliases | 577 kB | [CC0-1.0](library/gene-aliases-human/2026-12-01/LICENSE.txt) |
| `gene-aliases-mouse` | Common names of genes, mouse | 2026-12-21 | 26,833 genes, 51,114 aliases | 483 kB | [CC-BY-4.0](library/gene-aliases-mouse/2026-12-21/LICENSE.txt) |

### Gene positions

| Entry | What it is | Version | Holds | Download | Licence |
| --- | --- | --- | --- | --- | --- |
| `gene-positions-human` | Gene positions, human | GRCh38.109 | 62,619 genes, 24 chromosomes, 46 arms | 989 kB | [No restrictions](library/gene-positions-human/GRCh38.109/LICENSE.txt) |
| `gene-positions-mouse` | Gene positions, mouse | GRCm39.109 | 56,916 genes, 21 chromosomes, 21 arms | 947 kB | [No restrictions](library/gene-positions-mouse/GRCm39.109/LICENSE.txt) |

### Orthologs

| Entry | What it is | Version | Holds | Download | Licence |
| --- | --- | --- | --- | --- | --- |
| `orthologs-human-mouse` | Orthologs (HCOP), human-mouse | 2026-10-01 | 21,880 pairs, 18,353 human, 19,039 mouse | 285 kB | [CC0-1.0](library/orthologs-human-mouse/2026-10-01/LICENSE.txt) |

<!-- END entries -->

## Licences

**A licence holds for its own folder, never for the whole repository.** Each
`library/<id>/<version>/LICENSE.txt` names the authors, the terms with the page
and the date they were read, what to cite, the files it was made from and what
was changed. Cite the source of what you use: the text is in that file, in
`library/library.json`, and in Cellucid's own exports.

`LICENSE` covers the scripts, the tests and the texts of this repository only.
Cellucid is an academic project: what is here may be shared for non-commercial
academic work, and much of it for more.

### What each licence asks of you

Whatever the licence, cite the source of what you use. Beyond that:

| Licence | Entries | To use it | To share the file, or one made from it |
| --- | --- | --- | --- |
| No restrictions | Gene positions | Nothing more | Nothing more |
| CC0-1.0 | Human gene names and common names, orthologs | Nothing more | Nothing more |
| CC-BY-4.0 | Hallmark, Reactome, WikiPathways, Gene Ontology, CollecTRI, mouse gene names and common names, the iHBCA, BTS and MAER models | Nothing more | Name the authors, link to the licence and say what you changed |
| CC-BY-SA-4.0 | KEGG MEDICUS | Nothing more; a company asks Kanehisa Laboratories first | The same as CC-BY-4.0, and offer a changed file under this licence too |
| GPL-3.0 | LIANA consensus | Nothing more | Pass the licence on with it, say what you changed, and offer a changed file under this licence too |
| MIT | CellPhoneDB | Nothing more | Keep the copyright line and the licence with it |
| Apache-2.0 | PROGENy | Nothing more | Pass the licence on with it and say what you changed |
| CC-BY-NC-ND-4.0 | Every model whose id begins with `celltypist-` | **Not for commercial use** | Only as it is, never cut, merged or trained further, and not for commercial purposes; name Genome Research Limited and the authors, and link to the licence and to https://www.celltypist.org |

These terms are about the files. What a method finds with them (enriched sets,
active pathways, the cell types a model gives your cells) is your own result: you
may publish it, citing the source. For commercial use, read the folder's
`LICENSE.txt` first: it says where the authors must be asked, as for KEGG
MEDICUS, two of CollecTRI's sources and CellTypist's models, and lists the
licence of each part of a collection. This is our reading of the licences, not
legal advice.

## How the app uses it

1. It reads the catalog, `library/library.json`, from
   `https://theislab.github.io/cellucid-library/`.
2. When a method needs an entry, it downloads that one file (the size is shown
   first), unpacks it, and checks its SHA-256 against the catalog.
3. It keeps the file in the browser, so the next use needs no network.

The request names the entry and says nothing about your data.

## The format

`library/library.json` is `{"schema": 1, "entries": [...]}`. An entry:

| Key | What it says |
| --- | --- |
| `id` | Its name, for good: `reactome-human` |
| `kind` | What the file is (below) |
| `title`, `organism` | `Reactome`; `human`, `mouse`, `human-mouse`, `macaque` (cynomolgus or rhesus) or `pig` |
| `genes` | How genes are named: `symbol`, or `ensembl` for Ensembl ids |
| `license` | `name` and `url`; `holder`, where the terms name whom to attribute the work to; `parts` lists what a collection is made of, each with its own licence |
| `citation`, `source` | What to cite (`text`, every work with its address; `url`, the first one's address), and the source's page |
| `madeFrom` | Only for an entry computed from others: `dataset`, `license`, `script`, `versions` |
| `facts` | Only for a `celltypist-model`: `about`, what it was trained on, in its authors' words where they give them |
| `versions` | Newest first: `version`, `path` (below `library/`), `bytes` (the download), `sha256` (of the **unpacked** content), `counts` |

A key that is not in this table is an error. Every file is gzip-compressed UTF-8
text with line feeds:

| Kind | File | Columns or fields |
| --- | --- | --- |
| `gene-sets` | `.gmt.gz` | A set a line: name, address, then its genes |
| `network` | `.tsv.gz` | `source`, `target`, `weight`, and for some `padj` |
| `ligand-receptor` | `.tsv.gz` | `ligand`, `receptor`; a complex is the genes of its parts with `_` between them. `counts.members`: the genes of every pair, one after another |
| `celltypist-model` | `.json.gz` | One object ([Cell type models](#cell-type-models)) |
| `gene-names` | `.tsv.gz` | `id` (Ensembl gene), `symbol`, `former` ([Gene names](#gene-names)) |
| `gene-positions` | `.tsv.gz` | `id` (Ensembl gene), `symbol`, `chromosome`, `start`, `end`, `arm` ([Gene positions](#gene-positions)); a symbol may be empty |
| `gene-aliases` | `.tsv.gz` | `symbol`, `name` (the gene's full name), `aliases` ([Common names](#common-names)) |
| `orthologs` | `.tsv.gz` | `human`, `human_id`, `mouse`, `mouse_id`, `sources` (how many of HCOP's sources give the pair); an id may be empty |

The tables have a header line. How to match them with data:
[Matching genes](#matching-genes).

**A published version never changes and is never removed**, so an analysis can be
repeated with the file it used. A newer source is a new version beside it.

## Cell type models

A `celltypist-model` is a model of [CellTypist](https://www.celltypist.org/): a
logistic regression with a row of weights for each cell type. CellTypist shares a
model as a Python pickle, which runs code as it is loaded. The file here is JSON
and runs nothing, and holds the model unchanged, number for number:

| Field | What it holds |
| --- | --- |
| `description` | What the model says of itself: its date, source, version and number of types |
| `cells` | How many cells it was trained on |
| `types`, `genes` | Their names, in the model's order |
| `weights` | A row a type, a column a gene |
| `intercepts` | One a type |
| `means`, `scales` | One a gene |

An array of numbers is `{"type": "f32" or "f64", "base64": …}`: the numbers'
bytes, the lowest first, as the published file has them. To predict a cell, take
the natural logarithm of 1 + its counts, scaled to 10,000 a cell. For each gene the
data and the model share, `z` is (value − mean) / scale, and 10 where it is above
that. A type's score is its intercept plus the sum of `z` times its weights. The type
with the highest score is the label, and 1 / (1 + e^−score) says how sure the
model is. To use a model in Python with CellTypist, download the published file:
its address is in the folder's `LICENSE.txt`.

## Gene names

**A set, a network, a pair or a model keeps the gene names of its source**, for human and mouse
alike: a GMT here is the published file, and a network has the names decoupler
gives it. Names change, though, so data named years ago call some genes
differently. `gene-names-human` and `gene-names-mouse` say which names are one
gene:

- `symbol` is the name in use: HGNC's for a human gene, that of Mouse Genome
  Informatics (MGI) for a mouse gene, and that of Ensembl 109 for a gene they do
  not name.
- `former` lists the names the gene had before, from the same three, with `|`
  between them; it may be empty. A former name leads to one `symbol` alone and is
  nobody's `symbol`: a name that could be two genes is left out, never guessed.
- A gene with several Ensembl ids has a row for each.

### Matching genes

A reader looks for each gene of a set in the data in this order, and **counts each
way apart**, so that a result can say how its genes were found:

1. **By name**, exactly as it is written.
2. **By id**, when the data have Ensembl ids: find the name in `symbol`, else in
   `former`, and take that gene's ids. It counts when the data have exactly one of
   them. Ignore the version at the end of an id (`.12`).
3. **By another name**: take the same gene's `symbol` and `former` names. It counts
   when the data have exactly one of them.

A gene found in none of these ways is missing. When two names of a set lead to one
gene of the data, count that gene once. A complex is found when all its parts are.

For example, of Hallmark's 4,384 human and 4,291 mouse genes, data made with 10x
Genomics' 2020-A references lack 59 and 86 by name. The table finds 53 and 68 of
them, by id or by another name; the other 6 and 18 are not in those references
under any name the table has.

### Common names

People write PD-1, CD20 and HER2 for PDCD1, MS4A1 and ERBB2. `gene-aliases-human` and
`gene-aliases-mouse` are for such a name, typed or pasted: beside each `symbol`
stand the gene's full `name` and its `aliases`, every other name HGNC or MGI gives
it, with `|` between them.

**Several genes may have one of these names** (CD25 is IL2RA, and ISG20 too), so a
reader tells the person all of them and takes none. That is why these tables are
apart from `gene-names-*`: a set, a network or a model is matched by those alone,
where a name leads to one gene.

A gene is found by the name as it is written, else ignoring case, else by its
letters and digits alone (`PD1`, `HER-2`). "PD-1" is a name of PDCD1; "PD1" is one
of PDCD1, SNCA and SPATA2. Genes that make no protein and have no other name are
left out.

## Gene positions

A method that reads expression along the genome, such as copy number, needs to
know where each gene lies. `gene-positions-human` and `gene-positions-mouse` say
it for every gene of Ensembl release 109 that is on a chromosome:

- `id` and `symbol` are the gene's Ensembl id and the name that release gives it;
  other names of the gene are in [`gene-names`](#gene-names).
- `chromosome` is `1` to `22` (mouse: `19`), `X` or `Y`, without `chr`. `start` and
  `end` are the gene's first and last base, counted from 1, on GRCh38 or GRCm39.
- `arm` is the chromosome's arm the gene begins on, `1p` or `1q`. A mouse
  chromosome has one arm, named like the chromosome.
- The genes are in the order of the genome: by chromosome, then `start`, then `id`.

Here the genes of the data are looked up in the file, not the other way round:
take the row with the gene's id, else the row with its name as `symbol`, else that
of another of its names by [Matching genes](#matching-genes). A few names belong
to several genes of the file. Where those lie on one arm, take the first; where
they do not, as for `Y_RNA`, the name has no position.

## Build it yourself

Python 3.11 or newer, with nothing to install:

```bash
python scripts/build.py fetch    # download the sources, each checked (about 220 MB)
python scripts/build.py check    # make every entry again and compare it with what is here
```

The same sources give the same content, byte for byte. To add a source or a
version, see `CONTRIBUTING.md`.

## Folders

| Path | What it holds |
| --- | --- |
| `library/` | The catalog and the published files: what the app reads |
| `sources/` | One file a source: addresses, byte counts, digests, terms, citations, entries. `held/` keeps the sources whose address does not keep its file |
| `licenses/` | The full licence texts, by SPDX name |
| `scripts/` | `build.py`, the recipes, the tables of gene names and positions, the reader of CellTypist's files, and `verify_catalog.mjs` |
| `tests/` | What must hold: the format, the terms, the recipes, the rebuild |

## Cellucid ecosystem

- [Web application](https://github.com/theislab/cellucid)
- [Documentation](https://docs.cellucid.com/en/latest/)
- [Python package](https://github.com/theislab/cellucid-python)
- [R package](https://github.com/theislab/cellucid-r)
- [Demo datasets](https://github.com/theislab/cellucid-datasets)
- [Community annotation repository](https://github.com/theislab/cellucid-annotation)
- [Custom dataset repository examples](https://github.com/theislab/cellucid-demo-custom-datasets)

## Citation

Cite the source of each entry you use, as its `LICENSE.txt` says, and Cellucid:

<!-- BEGIN cellucid-citation (generated from CITATION.cff in theislab/cellucid; do not edit) source-sha256=4b12f9517a20c0e915bcfc2de6ea086f219d50316be1689c96bc0b8fffecf3ca body-sha256=e721926c2b021b04737611b6e36022204b765785262b709625d933ffaeb8d42c -->
If you use Cellucid, please cite it with the version you used:

Inecik, K. *Cellucid*, version x.y.z. https://www.cellucid.com

**Cite** at the foot of the web app and `citation("cellucid")` in R give it with your version. BibTeX and other formats: [Citing Cellucid](https://docs.cellucid.com/en/latest/citing.html).
<!-- END cellucid-citation -->
