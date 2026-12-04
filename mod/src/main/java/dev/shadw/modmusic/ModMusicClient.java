package dev.shadw.modmusic;

import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.resources.ResourceLocation;

/**
 * Minecraft Mod Music, standalone: adds the soundtrack for each of Khemet, Olympia and Asgard that is installed
 * and does not already carry its own music (a mod that does says so with "custom": {"minecraft-mod-music": true}).
 */
public class ModMusicClient implements ClientModInitializer {
	@Override
	public void onInitializeClient() {
		ModMusic.commandRoot("modmusic");
		for (String ns : new String[] {"khemet", "olympia", "asgard"}) {
			FabricLoader loader = FabricLoader.getInstance();
			boolean builtIn = loader.getModContainer(ns).map(c -> c.getMetadata().containsCustomValue("minecraft-mod-music")).orElse(false);
			if (loader.isModLoaded(ns) && !builtIn) {
				ModMusic.init(ns, ResourceLocation.fromNamespaceAndPath("modmusic", "cues/" + ns + ".json"), "modmusic");
			}
		}
	}
}
