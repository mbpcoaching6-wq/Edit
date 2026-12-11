# Food grid reels (hammer curl + lat raise)

Format copied from a 9 s reel (33k likes): one still gym shot, three white headings, four food cut-outs under each, trending sound, caption "Follow for more".

- **Hammer curl:** Eat before training (cream of rice, honey, banana, rice cakes) / Eat after training (chicken, rice, Greek yoghurt, blueberries) / Eat before bed (cottage cheese, kiwi, dark chocolate, almonds)
- **Lat raise:** Eat when cutting (chicken, egg whites, strawberries, popcorn) / Eat when bulking (bagels, granola, whole milk, beef mince) / Eat every day (eggs, oats, Greek yoghurt, berries)

The food photos were generated on Higgsfield (22 images, gpt_image_2_6, white background). `food_cut.py` removes the background by flood-filling from the edges, and `food_grid.py` draws the overlay and renders 9 s from 1.0 s of each clip.
The videos have no audio: add a trending sound in the Instagram app when posting.
