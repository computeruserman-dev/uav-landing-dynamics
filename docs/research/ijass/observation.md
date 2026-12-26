# When a longer observation changes the selected mount

[Decision records](../../../data/ijass/observation/episodes.csv) · [Work terms](../../../data/ijass/observation/contact.csv) · [Strike times](../../../data/ijass/observation/return.csv) · [How to reproduce the checks](../../../simulation/ijass/README.md#contact-work-and-observation-time)

These analyses follow review of the [first journal version](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/9d1d8931ce5a90ccd44ba59ebe16455f42622703/paper/ijass). They use the [original design](protocol.md) and leave all decisions and exclusions in place.

## How much of the record does E use?

The first contact episode ends at complete separation or at the observation limit if the feet never all clear the pad. Within each of the 159 complete original decisions, take all 24 records of every mount that satisfies the full screen. Classify a decision by whether none, some or all of these records end the first episode early. Compare the winners of Q, E and P at both time levels. The table restricts the analysis to the 96 cases with different Q and P winners.

| Records containing a release | Decisions | Released records / eligible records | E selects P's mount | Every eligible mount has E = P after maximization |
|---|---:|---:|---:|---:|
| None | 51 | 0 / 14,688 | 51 | 51 |
| Some | 38 | 3,854 / 10,896 | 18 | 9 |
| All | 7 | 1,944 / 1,944 | 0 | 0 |

In the first row the two observation windows coincide throughout. In the second, separate phase maxima can agree for every mount even if some records are shortened. Of the 69 choices recovered by E, 60 have matching E and P values for every eligible mount and nine have a matching winner despite different maxima for at least one mount. The seven cases in the last row describe this sample only. The [tests](../../../simulation/ijass/tests/test_episodes.py) include a constructed case in which every trajectory has a release and E and P still select the same mount.

The [last time of a passive gear-force maximum](../../../data/ijass/observation/peak_times.csv) among the 138,239 complete cases was 0.287762 s from touch. This observation is conditional on the inputs and numerical history. The unresolved encounter remains excluded. Force agreement over a short window cannot establish all later contacts, stroke, reaction and terminal motion.

## Work during renewed compression

For each foot define the signed free tip height $u_i=z-h+x_i\theta-y_i\phi$ and local pad height $w_i=b-s+x_i\Theta-y_i\Phi$. Both are positive upwards and $g_i=u_i-w_i$. In loaded contact $\dot\delta_i=\dot w_i-\dot u_i$. A descending pad can compress the gear when the aircraft descends faster. The work supplied to the leg by the pad is $W_w=\int\sum_i N_i\dot w_i\,dt$. The force on the airframe does work $W_u=\int\sum_i N_i\dot u_i\,dt$. For the massless elements,

$$
W_w-W_u
= \Delta\left(\tfrac12 k_g\sum_i\delta_i^2\right)
+ \int\sum_i(N_i-k_g\delta_i)\dot\delta_i\,dt .
$$

As a second balance, the change in kinetic energy of the airframe, including pitch, equals $W_u+\int (T-mg)\dot z\,dt$ for the zero-roll example. The spring energy measured about the static stroke reference is $K_p s^2/2$. It is distinct from the work of the pad at the contact points.

For the rail case in Fig. 2(a), C25D10, 0.20 m/s, 60 ms and 255°, the first trough at 54.462 ms precedes the force maximum at 92.977 ms. Over this interval the mean free tip descends 5.400 mm and the mean surface descends 1.351 mm. All 1,001 sampled pad velocities at each pair of feet are negative. The integral gives $W_w=-28.87$ mJ and $W_u=-123.34$ mJ. The leg springs gain 90.64 mJ and the legs dissipate 3.83 mJ. Both balance residuals stay below $10^{-10}$ J in all three step checks. This explains one example without attributing every later peak to the same energy source.

## First strike after flight

The [event sequence](../../../data/ijass/examples/events.csv) for C25D10 in Fig. 2(b) has active sets 6, 15, 9, 0, 9 and 15, where feet 1 and 4 form the front pair (9) and 2 and 3 the rear pair (6). At 45.85 ms all feet are clear. At 71.73 ms the front pair returns at a nominal-input phase advanced to 30.73°. The rear gap is still 52.6 µm. The rear pair returns at 72.03 ms, and the later force peaks at 99.33 ms. The independent roots agree with the [event table](../../../data/ijass/examples/events.csv) to within 10 ns. These figures describe computed times. Observing the same sequence on a rig would require synchronized, signed tip clearance measurements with calibrated spatial and temporal uncertainty.
