# What a looped model can’t reuse

We ran the same twelve layers three times. On the first two passes, the model picked about five of the same eight experts for each token, on average. How often did it pick exactly the same set? Less than two percent of the time.

I wanted to know whether we could use that repetition to run Neutrino-2 faster on a Mac. We were adding the model to [lunatic-local](https://github.com/lunaroute/lunatic-local/pull/196), an open-source inference engine. The constraint I cared about was independence. Our Rust and Metal implementation had to read the published Mac weights and generate answers without calling Fermion’s runtime.

## The second trip through layer six

A mixture-of-experts layer has a collection of small neural networks. A router picks a few for each token. If you have already paid to bring their weights into the GPU, it is tempting to find a way to use them again.

Neutrino-2 has 24 sets of layer weights. It visits the middle twelve three times, for 48 visits in total. Each return to layer six starts with a saved input. Gates mix in information from the preceding pass. The same token can now take a different route. Even an expert that gets picked again can receive different numbers.

We recorded the choices for 10,752 tokens of a meeting transcript. Then we simulated a schedule that combined work from different passes. At 32 slots per group, it appeared to need 31% fewer groups of work than processing the chunks separately.

The comparison was unfair. We had also tripled the number of chunks available to fill each group. When we gave an ordinary batch the same capacity, the clever schedule needed about 2.6% **more** groups. We had measured a benefit of batching. We could get it without managing three passes in flight.

## The answer looked right

Another experiment split the arithmetic between two kernels according to prompt length. It reproduced every one of 24 short replies from our previous build. It also failed two tests.

One test asked the model to read the same prompt in different-sized pieces. Another compared an edited conversation with a fresh start. The scores the model assigned to possible next tokens changed. A reader looking at the winning word would have missed it. We kept the larger buffer, switched off the new matrix path, and both failures disappeared.

The version we submitted uses a common order of arithmetic across different batch sizes. We also checked it against Fermion by feeding both engines the same history at every step. They agreed on 1,533 of 1,536 decisions. Three differences remain.

## Which wait did we shorten?

On an M4 Max, we got the first text sooner on all six fresh documents we tried. Together they took about 67 seconds to first text, against Fermion’s 74. On short coding problems, Fermion generated the rest faster. Its median completion time was 93 milliseconds lower.

If you bring the companion to your own AI, try asking it to defend the schedule we discarded. What would it have to measure to change my mind? Then give it the architecture of a model you care about. Ask which of our tests it would keep.
