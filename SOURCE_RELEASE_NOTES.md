# Release provenance

This archive contains a release copy of the study. The original sealed files and first-run records are retained unchanged in the supplied local package. This copy removes absolute workstation paths. It does not replace or reseal the originals.

The original freeze manifests remain historical records. Checking the original seal against this release copy reports changed protocol paths and missing private build inputs; it must not be presented as a matching original seal. MANIFEST.sha256 is the earlier publication inventory. After the setup-guide correction below, RELEASE_FILES.sha256 records the current distributed files; neither inventory replaces an original execution seal.

The upstream Cosine implementation has no stated license. Its source, binaries, raw acquisition files and source-diff excerpts are withheld. The exported selection and repricing implementations are the study's own code. Build receipts requiring the withheld upstream inputs cannot be reproduced from this archive alone. Source references and published model outputs remain available.

Public copies of execution records may contain relative path substitutions. Their original receipt hashes refer to original local bytes. The table below records both versions; numerical research results are not changed by these substitutions. The README also has a portability note added by the release builder.

The presentation pass corrected budget playback and disclosure behavior. It also changed the price-comparison wording to “about 0.5%”: the saved maximum is 0.5494505%, so 0.5% is a rounded description, not an exact upper bound. No new scientific run was made during this pass.


The prepared sites use an absolute root base by default, with a configurable absolute prefix. Not-found assets and home links were checked from a nested missing address. Source downloads are linked from the site; the download output is generated after the release copy to avoid recursive self-archives.

## Original and release-copy hashes

| File | Original SHA-256 | Release SHA-256 |
|---|---|---|
| AMENDMENT-1.md | 5632e1d6de237764de9e8711ba8ce0b44e2a04506ddd02f6d5d52f136415b6d5 | c4103a918eff510d94886bb88b1688c35bc45e8103e53acc295aa688ed362b91 |
| AMENDMENT-2.md | cd35a4d11f740f013502daf3e2d82b3c5c3b50f5055851cbe9f74e0af7705464 | d1b5b274958ccb3449b826414061743b6fabf01a3274982c6b68acb5d985c1fe |
| PROTOCOL.md | fa308db00d1a32116830a3e0f0e9d4ac4949f035729dec7848bae22f9b4b20a6 | 98e5c6491836c7ae6fdfc5e6439080b21a7f334142bd81624fd3d9fc544a6fc8 |
| README.md | 48927cee413634997dc5f0da0557849d8f6f2218911e81180054c83b775d7f4d | 8d2eb5f0b3c966b11f3429bf288c2bcea06719c88b7233196b074f1138da9f27 |
| results/amendment-1-rerun.json | edbd0c3f825ef461f06286258acd45ffddb4d42a4289381b9983bb64d157324b | e44e73c4538d5a687efc9b9d89343ad5e5a700862c2bf89d571e8d12d7774115 |
| results/amendment-1-run.json | 25997285ee56263755ff49ec0e36888592b57e65afeee3f08596677e76350cd4 | 0c694e51bdb2f87632c7d9bee21a3197e8f20b762c5b6fcd7a698f1708db230c |
| results/amendment-2-rerun.json | 52ac4f6f14aec0713a9d769736a343de47a07d17b68304c86efe3a96cb260cfd | f0a6665967ce28e9529df788f800038fd16e008f730246c790d062b8b23aaf87 |
| results/amendment-2-run.json | 521cb15ad48513cae2c1dc1a30e5e83b3846c73083415474fb54f3780a392624 | 6e8bead2db21f21bfc9b082eeaa0b2446e049cfa30d3564e7292f2bb1257e0a7 |
| results/baseline/B1-pristine-default/workload.json | 4ab8376f55941f0b1835e3bbfe8ac59aeecf5b501fa1dea0657f392e44b21e81 | de82766258d62ed9c7ee37608cbbaffc1402fad81c8972e495a06dbe1e42b325 |
| results/baseline/B2-dump-default/workload.json | e3fc4c3bf0a17ae94cd3a3beea8f2e22353eb6b40fe16aa7eda79c8e7e27fa17 | 5b50c943f02bd50cb67e5ebab297507fe8ebd048f4110434a5e32da050299c40 |
| results/baseline/B2b-dump-default/workload.json | e3fc4c3bf0a17ae94cd3a3beea8f2e22353eb6b40fe16aa7eda79c8e7e27fa17 | 5b50c943f02bd50cb67e5ebab297507fe8ebd048f4110434a5e32da050299c40 |
| results/baseline/B3-devD-N1e10/workload.json | b2e505028e5580f957784db33aa14ebedfbde728ed063e27cd534923a20c7276 | acb8ec2a3ed358941a606da11785c431a5c74a04d8183d02d3540d1d30c40d8c |
| results/baseline/B3-devD-N1e11/workload.json | a29303220d1042dd271b159b2913c5d41f7418fdaef1b413ffefd92098a11500 | a6f1cf70e292c90441c5f7fb2879ba82f814f3e9df7315af50fa4d817672f279 |
| results/baseline/B3-devD-N1e12/workload.json | 96030998d9d4c8ae4f00356ef9b5ddd9f68cc01c9a2ad2970ff6b492c4b39df5 | 74e8bb24aee7a821ca234b2528f7dd8f624eb8c74a832c3b999778a6eda2602d |
| results/build-equivalence-run.json | 36df0c97a2c1127ecebad26f439a02884d12603530fd88b88fbd5d1db7f3a015 | a3c6539478eac2f24fa8d2998e1dc0de51a0be7c870e4b836cd141003943c1db |
| results/extension/amend-1-main/continua/workload-A/workload.json | ebc9452356ed12f8e22dd1e2c12006ae0c1a889621a95a8571a64da16adf770b | 4730367cbbb55c91c1491783f01de60508b8716675a211689c5efed1be23c5eb |
| results/extension/amend-1-main/continua/workload-B/workload.json | 085c5e6289ee7def7d5a850bb0734d061d8b9202a125c862896eaa1f4ca2d2d3 | 14db0b8b9e91539ae30277b24e0075557db15a802cfe6a90aab3c27da7be03ea |
| results/extension/amend-1-main/continua/workload-C/workload.json | 1c3e0df96aed647900abea0ff8b5be3d4dc4d42e66eafd420eb31334f6ecaedd | 844d13cea3d4bb22e85cc12f31a693df3702cf46aa3d749005eb0f012cef3f0a |
| results/extension/amend-1-main/continua/workload-D/workload.json | 96030998d9d4c8ae4f00356ef9b5ddd9f68cc01c9a2ad2970ff6b492c4b39df5 | 74e8bb24aee7a821ca234b2528f7dd8f624eb8c74a832c3b999778a6eda2602d |
| results/extension/amend-1-main/continua/workload-E/workload.json | 560cd5b67568c5fdbf23fc372ad56b5f45fba603c23fead00508648f5f7cf041 | e4d8ef9172466f850fe1446fab2e5586384f8cc7710adaff98f651d377a19cd0 |
| results/extension/amend-1-main/continua/workload-F/workload.json | 3644b35de0b7b30710cd0b9996942d08c95f082b9b1f7db718a12a31e0a72880 | 3bde54cefd267dc7ee0ff4a7cceb98ef2378a68a2fdbc83ac35d5fd34a43723c |
| results/extension/amend-1-main/continua/workload-G/workload.json | 13f54bd307fa04ca0b83fc1635e0e66b86e58f4f77426eef0c0a5d6e4f1b90cf | f95d755367d4744f14ee72ec25af61bd2d3dba5c74edaf5bd0aa750485928938 |
| results/extension/amend-1-main/continua/workload-H/workload.json | 67b07041442900d99dfd45cbb9a28a1936eba790b10a3155c97158c432682551 | b9dea32d2fe2f7e589203662bb3f1a9e7531325c27efb0412bca25627b165c0e |
| results/extension/amend-1-main/continua/workload-I/workload.json | 219a78f0911862d0d4a69c3aa7b40fb4671fe103c87d3796f775b8f058dd11d5 | cac6f529d2a81ad9e0e9738a208a4998c76bdedbe20697bece17a679d4f5dfdf |
| results/extension/amend-1-main/continua/workload-J/workload.json | 58a550918827e13233655f36cd7adf6c3fc4fd3b6e1467b47ddd1e58caab8b9b | 08028135364add0a8e7f91c9ef4883c49dc4477a1af7516495055562a7dccd95 |
| results/extension/amend-1-rerun/continua/workload-A/workload.json | ebc9452356ed12f8e22dd1e2c12006ae0c1a889621a95a8571a64da16adf770b | 4730367cbbb55c91c1491783f01de60508b8716675a211689c5efed1be23c5eb |
| results/extension/amend-1-rerun/continua/workload-B/workload.json | 085c5e6289ee7def7d5a850bb0734d061d8b9202a125c862896eaa1f4ca2d2d3 | 14db0b8b9e91539ae30277b24e0075557db15a802cfe6a90aab3c27da7be03ea |
| results/extension/amend-1-rerun/continua/workload-C/workload.json | 1c3e0df96aed647900abea0ff8b5be3d4dc4d42e66eafd420eb31334f6ecaedd | 844d13cea3d4bb22e85cc12f31a693df3702cf46aa3d749005eb0f012cef3f0a |
| results/extension/amend-1-rerun/continua/workload-D/workload.json | 96030998d9d4c8ae4f00356ef9b5ddd9f68cc01c9a2ad2970ff6b492c4b39df5 | 74e8bb24aee7a821ca234b2528f7dd8f624eb8c74a832c3b999778a6eda2602d |
| results/extension/amend-1-rerun/continua/workload-E/workload.json | 560cd5b67568c5fdbf23fc372ad56b5f45fba603c23fead00508648f5f7cf041 | e4d8ef9172466f850fe1446fab2e5586384f8cc7710adaff98f651d377a19cd0 |
| results/extension/amend-1-rerun/continua/workload-F/workload.json | 3644b35de0b7b30710cd0b9996942d08c95f082b9b1f7db718a12a31e0a72880 | 3bde54cefd267dc7ee0ff4a7cceb98ef2378a68a2fdbc83ac35d5fd34a43723c |
| results/extension/amend-1-rerun/continua/workload-G/workload.json | 13f54bd307fa04ca0b83fc1635e0e66b86e58f4f77426eef0c0a5d6e4f1b90cf | f95d755367d4744f14ee72ec25af61bd2d3dba5c74edaf5bd0aa750485928938 |
| results/extension/amend-1-rerun/continua/workload-H/workload.json | 67b07041442900d99dfd45cbb9a28a1936eba790b10a3155c97158c432682551 | b9dea32d2fe2f7e589203662bb3f1a9e7531325c27efb0412bca25627b165c0e |
| results/extension/amend-1-rerun/continua/workload-I/workload.json | 219a78f0911862d0d4a69c3aa7b40fb4671fe103c87d3796f775b8f058dd11d5 | cac6f529d2a81ad9e0e9738a208a4998c76bdedbe20697bece17a679d4f5dfdf |
| results/extension/amend-1-rerun/continua/workload-J/workload.json | 58a550918827e13233655f36cd7adf6c3fc4fd3b6e1467b47ddd1e58caab8b9b | 08028135364add0a8e7f91c9ef4883c49dc4477a1af7516495055562a7dccd95 |
| results/extension/amend-2-main/continua/N-2000000000000/workload-A/workload.json | 2106c9ef253f85d77404ff65c5856e288257ccb5a371f2b98ebe1cf20f19bf74 | 3f7fb33e7fb892a54b4a780cb3d900d187e311969296448acb8b51d1691e114c |
| results/extension/amend-2-main/continua/N-2000000000000/workload-B/workload.json | f0558315d949086cf1417f0861c1429f57a1c8f5362e15de6292eac2b409defa | 604fb1c90918f431fab4e655c576af7284a8f4c69131bfcd4d1545c04d3d8e25 |
| results/extension/amend-2-main/continua/N-2000000000000/workload-C/workload.json | f796852de4102474441c31f838b9ebbe194a59eaa6f0a8191871dee0eba24565 | dcf3700f9fb95bd4c101824ecaa1fbce62338d0c7bda2aaf731e3ca16feb4390 |
| results/extension/amend-2-main/continua/N-2000000000000/workload-E/workload.json | 241adc684923eef03f253d98b879915af948a9fba6c8fa3b6440fa0012c27137 | 526fe741dd6d4738104d7c64469ab7da45ba1932708dddcb0244b1aafaed2cb7 |
| results/extension/amend-2-main/continua/N-2000000000000/workload-F/workload.json | 62e8f3906238487363d8ea2f938ef86e88c44a66037c6a75c8ebfeb7f18c48a3 | 7addf1b5cbbca99525605d468afbb83ed6a5405afbbdb4adc1e9348af2a42e5a |
| results/extension/amend-2-main/continua/N-2000000000000/workload-G/workload.json | 0721803aee5f9a3e6cd2ff593bc9a504ccd8eaea1e4c9f552f662d772346df8a | 54c0147a761c0a91d12315676ac5a3c2e1200c5d476b2b5efc72a93a39589332 |
| results/extension/amend-2-main/continua/N-2000000000000/workload-H/workload.json | be5e90594723b3d5e7529fea2f471db4c3001581944ea88043eb7cc20a07e778 | 346af5e26fdb8f9abd369684c8fee15c9458ee372bfdbd2de89a6654ff3d5022 |
| results/extension/amend-2-main/continua/N-2000000000000/workload-I/workload.json | 968f0ffbf9c597701162879d830ba0297397b347c433bc74e07e041499b11eaf | 73eeb5452b4f14303f2efead73b0b4b0a9acdf0b61cb67524fec82154619cbc9 |
| results/extension/amend-2-main/continua/N-2000000000000/workload-J/workload.json | aa9fa9a9a6ba2d3f433644015b2ebfd9dd5db9d10945379400690baa964a35e0 | 77f616f7eeb65a9361c71e13102b9f073aa1b69c5111f2526afee5c6a134ee4f |
| results/extension/amend-2-main/continua/N-500000000000/workload-A/workload.json | a6a76653a51af702dfe01b717913ff3bad209409ff6ba4de5030fb78099ae49b | 8deba9efd7da2d56b78ecffad225b87b6da6363433dd8f26dde113b75db08c12 |
| results/extension/amend-2-main/continua/N-500000000000/workload-B/workload.json | 67a4d6da5be58a736242f660411f81ad7d03067f20e54a04fa696214f54e6614 | 34353ecde3515e3fee81eee592e6d1d47b257bbb055f96a4259c8317c91e896a |
| results/extension/amend-2-main/continua/N-500000000000/workload-C/workload.json | e022dc2a3af6fb1236d29c2187e46d23fb7aa72b34f9da35056d5b5b3c30d6a9 | ce09cf481fa22e64b74ee0d2ccab59ffab4bd4d1a13c8a0b210ea626cc31b740 |
| results/extension/amend-2-main/continua/N-500000000000/workload-E/workload.json | 6f3e523f6eafc4756d242cdf10546ca3997f05f38ea5d1b1c73a374b3f427828 | b912275eb17b8ffdad05f6daf40f8c5e1694a271a715342a84fce7c835ae19fa |
| results/extension/amend-2-main/continua/N-500000000000/workload-F/workload.json | 8d555df838ce9ed41f116e7366845f9b96ee2dc1428df81ca2a9a4fe8fa8c750 | 92e251162aa6e82bcec2f135800164888bfe3f82f248b76f08cea5e19ea9a85c |
| results/extension/amend-2-main/continua/N-500000000000/workload-G/workload.json | 17dbb7f61cf90deb8fddfe7947097fea751e154ee611ff7d9257e06ed6336ff8 | d1f62f727c0091fd33e4d04dbf869de3a41a581bda9b1e4a47c0720171450c71 |
| results/extension/amend-2-main/continua/N-500000000000/workload-H/workload.json | cd0356c3caf913d02fcd0f47d379c57c8e1d538db01ae24704fd443ab81ea149 | 3e8d9625e453e39195663d78b5709dc3a0b7e4dc81229e9a04c179cb108a8acf |
| results/extension/amend-2-main/continua/N-500000000000/workload-I/workload.json | 7b5747edafba0f99ba3286ba0876a59a148bf2908d2a067308376aa2ee608f46 | e136b53670ba8c9d7898b5fb78e1592d33c3313509deee7db8d72d67d9f7e9cd |
| results/extension/amend-2-main/continua/N-500000000000/workload-J/workload.json | d12876369937b60a1bfc5c73b0115431b67505be174760d6f20d9a0ceb684687 | a86fd7a77c5f43023a830fa7817c342cdb965998de05210fc04a2211acec8f74 |
| results/extension/amend-2-rerun/continua/N-2000000000000/workload-A/workload.json | 2106c9ef253f85d77404ff65c5856e288257ccb5a371f2b98ebe1cf20f19bf74 | 3f7fb33e7fb892a54b4a780cb3d900d187e311969296448acb8b51d1691e114c |
| results/extension/amend-2-rerun/continua/N-2000000000000/workload-B/workload.json | f0558315d949086cf1417f0861c1429f57a1c8f5362e15de6292eac2b409defa | 604fb1c90918f431fab4e655c576af7284a8f4c69131bfcd4d1545c04d3d8e25 |
| results/extension/amend-2-rerun/continua/N-2000000000000/workload-C/workload.json | f796852de4102474441c31f838b9ebbe194a59eaa6f0a8191871dee0eba24565 | dcf3700f9fb95bd4c101824ecaa1fbce62338d0c7bda2aaf731e3ca16feb4390 |
| results/extension/amend-2-rerun/continua/N-2000000000000/workload-E/workload.json | 241adc684923eef03f253d98b879915af948a9fba6c8fa3b6440fa0012c27137 | 526fe741dd6d4738104d7c64469ab7da45ba1932708dddcb0244b1aafaed2cb7 |
| results/extension/amend-2-rerun/continua/N-2000000000000/workload-F/workload.json | 62e8f3906238487363d8ea2f938ef86e88c44a66037c6a75c8ebfeb7f18c48a3 | 7addf1b5cbbca99525605d468afbb83ed6a5405afbbdb4adc1e9348af2a42e5a |
| results/extension/amend-2-rerun/continua/N-2000000000000/workload-G/workload.json | 0721803aee5f9a3e6cd2ff593bc9a504ccd8eaea1e4c9f552f662d772346df8a | 54c0147a761c0a91d12315676ac5a3c2e1200c5d476b2b5efc72a93a39589332 |
| results/extension/amend-2-rerun/continua/N-2000000000000/workload-H/workload.json | be5e90594723b3d5e7529fea2f471db4c3001581944ea88043eb7cc20a07e778 | 346af5e26fdb8f9abd369684c8fee15c9458ee372bfdbd2de89a6654ff3d5022 |
| results/extension/amend-2-rerun/continua/N-2000000000000/workload-I/workload.json | 968f0ffbf9c597701162879d830ba0297397b347c433bc74e07e041499b11eaf | 73eeb5452b4f14303f2efead73b0b4b0a9acdf0b61cb67524fec82154619cbc9 |
| results/extension/amend-2-rerun/continua/N-2000000000000/workload-J/workload.json | aa9fa9a9a6ba2d3f433644015b2ebfd9dd5db9d10945379400690baa964a35e0 | 77f616f7eeb65a9361c71e13102b9f073aa1b69c5111f2526afee5c6a134ee4f |
| results/extension/amend-2-rerun/continua/N-500000000000/workload-A/workload.json | a6a76653a51af702dfe01b717913ff3bad209409ff6ba4de5030fb78099ae49b | 8deba9efd7da2d56b78ecffad225b87b6da6363433dd8f26dde113b75db08c12 |
| results/extension/amend-2-rerun/continua/N-500000000000/workload-B/workload.json | 67a4d6da5be58a736242f660411f81ad7d03067f20e54a04fa696214f54e6614 | 34353ecde3515e3fee81eee592e6d1d47b257bbb055f96a4259c8317c91e896a |
| results/extension/amend-2-rerun/continua/N-500000000000/workload-C/workload.json | e022dc2a3af6fb1236d29c2187e46d23fb7aa72b34f9da35056d5b5b3c30d6a9 | ce09cf481fa22e64b74ee0d2ccab59ffab4bd4d1a13c8a0b210ea626cc31b740 |
| results/extension/amend-2-rerun/continua/N-500000000000/workload-E/workload.json | 6f3e523f6eafc4756d242cdf10546ca3997f05f38ea5d1b1c73a374b3f427828 | b912275eb17b8ffdad05f6daf40f8c5e1694a271a715342a84fce7c835ae19fa |
| results/extension/amend-2-rerun/continua/N-500000000000/workload-F/workload.json | 8d555df838ce9ed41f116e7366845f9b96ee2dc1428df81ca2a9a4fe8fa8c750 | 92e251162aa6e82bcec2f135800164888bfe3f82f248b76f08cea5e19ea9a85c |
| results/extension/amend-2-rerun/continua/N-500000000000/workload-G/workload.json | 17dbb7f61cf90deb8fddfe7947097fea751e154ee611ff7d9257e06ed6336ff8 | d1f62f727c0091fd33e4d04dbf869de3a41a581bda9b1e4a47c0720171450c71 |
| results/extension/amend-2-rerun/continua/N-500000000000/workload-H/workload.json | cd0356c3caf913d02fcd0f47d379c57c8e1d538db01ae24704fd443ab81ea149 | 3e8d9625e453e39195663d78b5709dc3a0b7e4dc81229e9a04c179cb108a8acf |
| results/extension/amend-2-rerun/continua/N-500000000000/workload-I/workload.json | 7b5747edafba0f99ba3286ba0876a59a148bf2908d2a067308376aa2ee608f46 | e136b53670ba8c9d7898b5fb78e1592d33c3313509deee7db8d72d67d9f7e9cd |
| results/extension/amend-2-rerun/continua/N-500000000000/workload-J/workload.json | d12876369937b60a1bfc5c73b0115431b67505be174760d6f20d9a0ceb684687 | a86fd7a77c5f43023a830fa7817c342cdb965998de05210fc04a2211acec8f74 |
| results/extension/main-1/continua/workload-A/workload.json | ebc9452356ed12f8e22dd1e2c12006ae0c1a889621a95a8571a64da16adf770b | 4730367cbbb55c91c1491783f01de60508b8716675a211689c5efed1be23c5eb |
| results/extension/main-1/continua/workload-B/workload.json | 085c5e6289ee7def7d5a850bb0734d061d8b9202a125c862896eaa1f4ca2d2d3 | 14db0b8b9e91539ae30277b24e0075557db15a802cfe6a90aab3c27da7be03ea |
| results/extension/main-1/continua/workload-C/workload.json | 1c3e0df96aed647900abea0ff8b5be3d4dc4d42e66eafd420eb31334f6ecaedd | 844d13cea3d4bb22e85cc12f31a693df3702cf46aa3d749005eb0f012cef3f0a |
| results/extension/main-1/continua/workload-E/workload.json | 560cd5b67568c5fdbf23fc372ad56b5f45fba603c23fead00508648f5f7cf041 | e4d8ef9172466f850fe1446fab2e5586384f8cc7710adaff98f651d377a19cd0 |
| results/extension/main-1/continua/workload-F/workload.json | 3644b35de0b7b30710cd0b9996942d08c95f082b9b1f7db718a12a31e0a72880 | 3bde54cefd267dc7ee0ff4a7cceb98ef2378a68a2fdbc83ac35d5fd34a43723c |
| results/extension/main-1/continua/workload-G/workload.json | 13f54bd307fa04ca0b83fc1635e0e66b86e58f4f77426eef0c0a5d6e4f1b90cf | f95d755367d4744f14ee72ec25af61bd2d3dba5c74edaf5bd0aa750485928938 |
| results/extension/main-1/continua/workload-H/workload.json | 67b07041442900d99dfd45cbb9a28a1936eba790b10a3155c97158c432682551 | b9dea32d2fe2f7e589203662bb3f1a9e7531325c27efb0412bca25627b165c0e |
| results/extension/main-1/continua/workload-I/workload.json | 219a78f0911862d0d4a69c3aa7b40fb4671fe103c87d3796f775b8f058dd11d5 | cac6f529d2a81ad9e0e9738a208a4998c76bdedbe20697bece17a679d4f5dfdf |
| results/extension/main-1/continua/workload-J/workload.json | 58a550918827e13233655f36cd7adf6c3fc4fd3b6e1467b47ddd1e58caab8b9b | 08028135364add0a8e7f91c9ef4883c49dc4477a1af7516495055562a7dccd95 |
| results/extension/rerun-1/continua/workload-A/workload.json | ebc9452356ed12f8e22dd1e2c12006ae0c1a889621a95a8571a64da16adf770b | 4730367cbbb55c91c1491783f01de60508b8716675a211689c5efed1be23c5eb |
| results/extension/rerun-1/continua/workload-B/workload.json | 085c5e6289ee7def7d5a850bb0734d061d8b9202a125c862896eaa1f4ca2d2d3 | 14db0b8b9e91539ae30277b24e0075557db15a802cfe6a90aab3c27da7be03ea |
| results/extension/rerun-1/continua/workload-C/workload.json | 1c3e0df96aed647900abea0ff8b5be3d4dc4d42e66eafd420eb31334f6ecaedd | 844d13cea3d4bb22e85cc12f31a693df3702cf46aa3d749005eb0f012cef3f0a |
| results/extension/rerun-1/continua/workload-E/workload.json | 560cd5b67568c5fdbf23fc372ad56b5f45fba603c23fead00508648f5f7cf041 | e4d8ef9172466f850fe1446fab2e5586384f8cc7710adaff98f651d377a19cd0 |
| results/extension/rerun-1/continua/workload-F/workload.json | 3644b35de0b7b30710cd0b9996942d08c95f082b9b1f7db718a12a31e0a72880 | 3bde54cefd267dc7ee0ff4a7cceb98ef2378a68a2fdbc83ac35d5fd34a43723c |
| results/extension/rerun-1/continua/workload-G/workload.json | 13f54bd307fa04ca0b83fc1635e0e66b86e58f4f77426eef0c0a5d6e4f1b90cf | f95d755367d4744f14ee72ec25af61bd2d3dba5c74edaf5bd0aa750485928938 |
| results/extension/rerun-1/continua/workload-H/workload.json | 67b07041442900d99dfd45cbb9a28a1936eba790b10a3155c97158c432682551 | b9dea32d2fe2f7e589203662bb3f1a9e7531325c27efb0412bca25627b165c0e |
| results/extension/rerun-1/continua/workload-I/workload.json | 219a78f0911862d0d4a69c3aa7b40fb4671fe103c87d3796f775b8f058dd11d5 | cac6f529d2a81ad9e0e9738a208a4998c76bdedbe20697bece17a679d4f5dfdf |
| results/extension/rerun-1/continua/workload-J/workload.json | 58a550918827e13233655f36cd7adf6c3fc4fd3b6e1467b47ddd1e58caab8b9b | 08028135364add0a8e7f91c9ef4883c49dc4477a1af7516495055562a7dccd95 |
| results/extension/rerun-2/continua/workload-A/workload.json | 4b226f7e4358630ce3a33c9c051e90938ea02d94db26bee7d03dba9357569f1d | 21420bbe02bb8d36364928d65579a9bee2cdfb0fc3a5abd0bb188c934cd7f245 |
| results/extension/rerun-2/continua/workload-B/workload.json | 3a2083e12dcf2225c0bbacc8008db5294b6e7d189caa938b4b72cc21a1f9b0d5 | de7d8cbfdaa2312ef3ebc06a7f5e43f2c872783de1b31ef09b16f17e0d11b0a6 |
| results/extension/rerun-2/continua/workload-C/workload.json | 60a4ae08a2f85a49144d82381741b11026d907b7504c4664414d7ba8abdba2f3 | 9590baa0e8bf55e831e4dd884202419d5566c1545e48a05f8c709e48b032ebe3 |
| results/extension/rerun-2/continua/workload-E/workload.json | b31b3e984f6f523400878159f55e4b9df079f7c2cb914e13f0531073b4d8e5ca | 0e8221493a2eba14ead83a1c94f861e11a66882cca05f2f6361b9c383dccddc8 |
| results/extension/rerun-2/continua/workload-F/workload.json | 567553ef959205901f30f78d2b13cc2992b17f02dda867e36bd36459377f08b5 | bfc1a08a73a12fc7f743750bc9aa7c30c78b2b3c419380b5bc5241cbc417da6f |
| results/extension/rerun-2/continua/workload-G/workload.json | 5568abf7072e615aab2b037d2155e07701e95f0fc62226494ef6c3c4e1b10de2 | 5669905dcc2a174adce641530f2f1cf495fa49c4c01944a3ccfadaaac5da434e |
| results/extension/rerun-2/continua/workload-H/workload.json | 75bbdc8456d3791f70ebba7ef2090f1186575d172295b0ec4ec64c4bea026be9 | 5fc5db50efcb6777b323ae9c0f11f8a7a6a1075f1d8463c248fb3b93323bef57 |
| results/extension/rerun-2/continua/workload-I/workload.json | 0be8d269548910f9a418430dc880c670dff035214c8b62e6bfedb0f4e41e577d | 818f51dd88a15875579612a88fb680897478c3a7b071f4dbeb884d9532654809 |
| results/extension/rerun-2/continua/workload-J/workload.json | 43caec88fff288046af584d3b7727b3c19c70eb19495dd784a7553dbf4202190 | cd78f68b3a625fd51aa47f527a09c1a49c6307724e757964ec0a9733b304e174 |
| results/extension-run.json | c0a7f7ae6f6a8ab35924ad1f155ab967c553ad5f8fefcc395785ff84cfaef45b | 885134e64795068a68c0c979af8c2c04f7f2df822cb30265335f357492b62c3e |
| results/rerun.json | 866dce7bcd17106da5a58644f9163528df085f497e15b4fd189c19b65a9fad5f | 702c612975d95bbedc3d5fff923595e2b6efa05939c82bf5158174df52065803 |
| scripts/build_env.sh | f1418d99687ceae9b844302d6c0b7bf15ad80240d5ae04031f2b35aa648967c3 | 818e632967c684f666fb34d5289ec46b9927ddce5909117a132f5808fd9e4dcf |

## Website copy, playback and release-build revision

Simplified comparison wording, headings and loading help, and labelled the saved regional ratios explicitly. Enabling reduced motion now pauses an active budget playback before hiding its controls. Numerical claims, saved configurations and study results are unchanged.

The public website builder now reads RELEASE_COPY_PROVENANCE.json. It accepts only the exact original-to-release hash mappings listed there, and explicitly identifies the 38 withheld execution receipts. The 38 mapped workload records differ only in their command's executable path; their workload parameters and binary hashes match the originals. Missing or changed inputs outside these exact mappings still fail. A successful public projection verifies the distributed results and selection rule; it does not revalidate the withheld original executions or the original protocol seal. The original strict projector was separately run against the unchanged local archive. Its scientific fields agree with the public data; the public data retains the earlier C48 qualification from "at most 0.5%" to "up to about 0.5%" and its corresponding data hash.

No model call, cloud benchmark run, new price acquisition, statistical resampling or research experiment was run for this revision.

## Setup-guide correction

The setup guides now distinguish the public website and saved-export checks from the historical experiment runners. The old build_env.sh is retained unchanged: its relative paths after directory changes are unsuitable as a portable installer. The original upstream source, binary and instrumentation patch remain withheld, and the public copy does not match the historical execution seals. The guides use an external private/.venv and identify the vendored helper as an import dependency rather than the complete original toolkit. The website build example supplies the actual hosted URL; noindex remains intentional. No scientific source, saved result, historical failure or protocol seal changed.

## Explorer scope clarification

The explorer now states that it selects from saved configurations at saved regional price ratios and excludes migration costs and transition time. The technical report treats dynamic switching costs as a separate problem (Section 10). The export help now gives the checker path from the repository root and describes its checks of choices, costs and counts. This is a presentation clarification; the selection rule, saved data, numerical results and export schema are unchanged.

## Rerun command path correction

The nine second-rerun workload manifests use relative executable paths. Their workload arguments and recorded binary hashes are unchanged.

| File | Original SHA-256 | Release SHA-256 |
|---|---|---|
| results/extension/rerun-2/continua/workload-A/workload.json | 4b226f7e4358630ce3a33c9c051e90938ea02d94db26bee7d03dba9357569f1d | 4730367cbbb55c91c1491783f01de60508b8716675a211689c5efed1be23c5eb |
| results/extension/rerun-2/continua/workload-B/workload.json | 3a2083e12dcf2225c0bbacc8008db5294b6e7d189caa938b4b72cc21a1f9b0d5 | 14db0b8b9e91539ae30277b24e0075557db15a802cfe6a90aab3c27da7be03ea |
| results/extension/rerun-2/continua/workload-C/workload.json | 60a4ae08a2f85a49144d82381741b11026d907b7504c4664414d7ba8abdba2f3 | 844d13cea3d4bb22e85cc12f31a693df3702cf46aa3d749005eb0f012cef3f0a |
| results/extension/rerun-2/continua/workload-E/workload.json | b31b3e984f6f523400878159f55e4b9df079f7c2cb914e13f0531073b4d8e5ca | e4d8ef9172466f850fe1446fab2e5586384f8cc7710adaff98f651d377a19cd0 |
| results/extension/rerun-2/continua/workload-F/workload.json | 567553ef959205901f30f78d2b13cc2992b17f02dda867e36bd36459377f08b5 | 3bde54cefd267dc7ee0ff4a7cceb98ef2378a68a2fdbc83ac35d5fd34a43723c |
| results/extension/rerun-2/continua/workload-G/workload.json | 5568abf7072e615aab2b037d2155e07701e95f0fc62226494ef6c3c4e1b10de2 | f95d755367d4744f14ee72ec25af61bd2d3dba5c74edaf5bd0aa750485928938 |
| results/extension/rerun-2/continua/workload-H/workload.json | 75bbdc8456d3791f70ebba7ef2090f1186575d172295b0ec4ec64c4bea026be9 | b9dea32d2fe2f7e589203662bb3f1a9e7531325c27efb0412bca25627b165c0e |
| results/extension/rerun-2/continua/workload-I/workload.json | 0be8d269548910f9a418430dc880c670dff035214c8b62e6bfedb0f4e41e577d | cac6f529d2a81ad9e0e9738a208a4998c76bdedbe20697bece17a679d4f5dfdf |
| results/extension/rerun-2/continua/workload-J/workload.json | 43caec88fff288046af584d3b7727b3c19c70eb19495dd784a7553dbf4202190 | 08028135364add0a8e7f91c9ef4883c49dc4477a1af7516495055562a7dccd95 |
