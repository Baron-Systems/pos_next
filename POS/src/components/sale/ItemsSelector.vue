<template>
	<div class="flex flex-col h-full bg-pos-bg">
		<!-- Item Groups Filter: searchable dropdown -->
		<div v-if="!compact" class="px-1.5 sm:px-3 pt-1.5 sm:pt-3 pb-1.5 sm:pb-2 bg-pos-card border-b border-pos-line flex items-center gap-2">
			<div class="w-64 max-w-full min-w-0">
			<SelectInput
				:model-value="selectedItemGroup || ''"
				:options="itemGroupOptions"
				:searchable="itemGroupOptions.length > 8"
				:search-placeholder="__('ابحث عن مجموعة...')"
				:no-results-text="__('لا توجد نتائج')"
				:max-displayed="itemGroupOptions.length"
				select-class="!h-9 !text-sm !bg-pos-card !border-pos-muted/30 hover:!bg-pos-bg"
				@change="(group) => itemStore.setSelectedItemGroup(group || null)"
			/>
			</div>
			<!-- Full screen on/off -->
			<button
				type="button"
				@click="toggleFullscreen"
				class="h-9 w-9 flex-shrink-0 flex items-center justify-center rounded-control border border-pos-muted/30 bg-pos-card text-pos-fg hover:bg-pos-bg hover:text-brand-link transition-colors"
				:title="isFullscreen ? __('Exit Full Screen') : __('Full Screen')"
				:aria-label="isFullscreen ? __('Exit Full Screen') : __('Full Screen')"
			>
				<FeatherIcon :name="isFullscreen ? 'minimize' : 'maximize'" class="w-4 h-4" />
			</button>
			<!-- Price list (only when the profile has several) -->
			<div v-if="hasMultiplePriceLists" class="w-32 sm:w-44 flex-shrink-0">
			<SelectInput
				:model-value="selectedPriceList"
				:options="priceListOptions"
				:placeholder="__('Price List')"
				:title="__('Price List')"
				select-class="!h-9 !text-sm !bg-brand-soft !border-brand/20 hover:!bg-brand/15"
				@change="emit('price-list-change', $event)"
			/>
			</div>
		</div>

		<!-- Cache Sync Indicator -->
		<div v-if="!compact && cacheSyncing" class="px-1.5 sm:px-3 py-1 bg-brand-soft border-b border-brand/20">
			<div class="flex items-center justify-center gap-2 text-[10px] sm:text-xs text-brand-link">
				<div class="animate-spin rounded-full h-3 w-3 border-b-2 border-brand"></div>
				<span>{{ __('Syncing catalog in background... {0} items cached', [cacheStats.items]) }}</span>
			</div>
		</div>

		<!-- Search Bar: Barcode (auto-clear) + Manual search (no auto-clear) -->
		<!-- Target (#cart-only-search-target) lives in POSSale and is created in the same
		     render as this list, before it is attached to the document: "defer" resolves it
		     after the render is in the page; without it the target is null and switching to
		     cart-only throws mid-render (items stay visible, cart missing). -->
		<Teleport defer to="#cart-only-search-target" :disabled="!compact">
			<div :class="compact ? 'bg-transparent border-0' : 'px-1.5 sm:px-3 py-1.5 sm:py-2 bg-pos-card border-b border-pos-line'">
			<div :class="compact ? 'flex flex-row items-center gap-1 sm:gap-2' : 'flex flex-row-reverse items-center gap-1 sm:gap-2'">
				<div class="flex flex-1 gap-1 sm:gap-2 min-w-0">
					<!-- Manual search: for typing, never auto-clears -->
					<div v-if="!compact" class="relative flex-1 min-w-0">
						<div class="absolute inset-y-0 start-2 sm:start-3 flex items-center pointer-events-none">
							<svg class="h-3.5 w-3.5 sm:h-4 sm:w-4 text-pos-muted/70" fill="none" stroke="currentColor" viewBox="0 0 24 24">
								<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/>
							</svg>
						</div>
						<input
							id="item-search-manual"
							ref="searchInputRef"
							:value="searchTerm"
							type="text"
							:placeholder="MANUAL_PLACEHOLDER"
							@input="handleSearchInput"
							@keydown="handleManualKeyDown"
							@blur="handleSearchBlur"
							@click="handleSearchClick"
							:class="[
								'w-full text-[11px] sm:text-sm border rounded-lg px-2 sm:px-3 py-2 ps-7 sm:ps-9 pe-8 focus:outline-none transition-all',
								'border-pos-muted/30 focus:ring-2 focus:ring-brand focus:border-transparent'
							]"
							:aria-label="__('Search items')"
						/>
						<button
							v-if="searchTerm && searchTerm.trim()"
							type="button"
							@click.stop="clearManualSearch"
							class="absolute inset-y-0 end-1 flex items-center justify-center w-6 h-full text-pos-muted/70 hover:text-pos-muted hover:bg-pos-bg rounded transition-colors touch-manipulation"
							:title="__('Clear search')"
							:aria-label="__('Clear search')"
						>
							<svg class="w-3.5 h-3.5 sm:w-4 sm:h-4" fill="none" stroke="currentColor" stroke-width="2.5" viewBox="0 0 24 24">
								<path stroke-linecap="round" stroke-linejoin="round" d="M6 18L18 6M6 6l12 12"/>
							</svg>
						</button>
					</div>
					<!-- Barcode input: hidden on mobile, shown on larger screens -->
					<div class="relative w-28 sm:w-36 flex-shrink-0 hidden sm:block">
						<div class="absolute inset-y-0 start-2 flex items-center pointer-events-none">
							<svg class="h-3.5 w-3.5 sm:h-4 sm:w-4 text-success" fill="none" stroke="currentColor" viewBox="0 0 24 24">
								<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v1m6 11h2m-6 0h-2v4m0-11v3m0 0h.01M12 12h4.01M16 20h4M4 12h4m12 0h.01M5 8h2a1 1 0 001-1V5a1 1 0 00-1-1H5a1 1 0 00-1 1v2a1 1 0 001 1zm12 0h2a1 1 0 001-1V5a1 1 0 00-1-1h-2a1 1 0 00-1 1v2a1 1 0 001 1zM5 20h2a1 1 0 001-1v-2a1 1 0 00-1-1H5a1 1 0 00-1 1v2a1 1 0 001 1z"/>
							</svg>
						</div>
						<input
							id="item-search"
							ref="barcodeInputRef"
							v-model="barcodeInputValue"
							type="text"
							:placeholder="BARCODE_PLACEHOLDER"
							@keydown="handleBarcodeKeyDown"
							@blur="handleSearchBlur"
							class="w-full text-[11px] sm:text-sm border-2 border-success bg-success-soft rounded-lg px-2 py-2 ps-7 pe-2 focus:outline-none focus:ring-2 focus:ring-success focus:border-transparent"
							:aria-label="__('Barcode scan')"
						/>
					</div>
				</div>
				<!-- Scanner / Auto toggles (optional, keep for manual search behavior) -->
				<div v-if="!compact" class="flex items-center gap-0.5 flex-shrink-0">
					<button
						@click="toggleBarcodeScanner"
						:class="[
							'p-1 sm:p-1.5 rounded transition-[background-color] duration-75 touch-manipulation',
							scannerEnabled ? 'bg-success-soft hover:bg-success/15 text-success' : 'hover:bg-pos-bg text-pos-muted'
						]"
						:title="scannerEnabled ? __('Barcode: ON') : __('Barcode: OFF')"
						:aria-label="scannerEnabled ? __('Disable barcode') : __('Enable barcode')"
					>
						<svg class="w-3.5 h-3.5 sm:w-4 sm:h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
							<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v1m6 11h2m-6 0h-2v4m0-11v3m0 0h.01M12 12h4.01M16 20h4M4 12h4m12 0h.01M5 8h2a1 1 0 001-1V5a1 1 0 00-1-1H5a1 1 0 00-1 1v2a1 1 0 001 1zm12 0h2a1 1 0 001-1V5a1 1 0 00-1-1h-2a1 1 0 00-1 1v2a1 1 0 001 1zM5 20h2a1 1 0 001-1v-2a1 1 0 00-1-1H5a1 1 0 00-1 1v2a1 1 0 001 1z"/>
						</svg>
					</button>
					<button
						@click="toggleAutoAdd"
						:class="[
							'p-1 sm:p-1.5 rounded flex items-center gap-0.5 text-[9px] sm:text-xs font-medium px-1 sm:px-2 touch-manipulation',
							autoAddEnabled ? 'bg-brand-soft hover:bg-brand/15 text-brand-link' : 'hover:bg-pos-bg text-pos-muted'
						]"
						:title="autoAddEnabled ? __('Auto-Add: ON (manual search)') : __('Auto-Add: OFF')"
						:aria-label="autoAddEnabled ? __('Disable auto-add') : __('Enable auto-add')"
					>
						<svg class="w-3 h-3 sm:w-3.5 sm:h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
							<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"/>
						</svg>
						<span class="hidden xs:inline">{{ __('Auto') }}</span>
					</button>
				</div>
				<div v-if="!compact" class="flex items-center gap-0.5 bg-pos-bg rounded-lg p-0.5 flex-shrink-0">
					<button
						@click="setViewMode('grid')"
						:class="[
							'p-1.5 sm:p-2 rounded transition-[background-color,box-shadow] duration-75 touch-manipulation',
							viewMode === 'grid' ? 'bg-pos-card shadow-sm' : 'hover:bg-pos-line active:bg-pos-line'
						]"
						:title="__('Grid View')"
						:aria-label="__('Switch to grid view')"
					>
						<svg class="w-4 h-4 sm:w-4.5 sm:h-4.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
							<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2V6zM14 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2V6zM4 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2v-2zM14 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2v-2z"/>
						</svg>
					</button>
					<button
						@click="setViewMode('list')"
						:class="[
							'p-1.5 sm:p-2 rounded transition-[background-color,box-shadow] duration-75 touch-manipulation',
							viewMode === 'list' ? 'bg-pos-card shadow-sm' : 'hover:bg-pos-line active:bg-pos-line'
						]"
						:title="__('List View')"
						:aria-label="__('Switch to list view')"
					>
						<svg class="w-4 h-4 sm:w-4.5 sm:h-4.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
							<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16"/>
						</svg>
					</button>
				</div>

				<!-- Sort Dropdown -->
				<div v-if="!compact" class="relative z-50">
					<button
						@click="toggleSortDropdown"
						data-sort-button
						:class="[
							'p-1.5 sm:p-2 rounded-lg transition-[background-color,box-shadow] duration-75 touch-manipulation border',
							sortBy
								? 'bg-brand-soft border-brand text-brand-link shadow-sm'
								: 'bg-pos-card border-pos-muted/30 text-pos-muted hover:bg-pos-bg active:bg-pos-bg'
						]"
						:title="sortBy
							? (sortOrder === 'asc'
								? __('Sorted by {0} A-Z', [getSortLabel(sortBy)])
								: __('Sorted by {0} Z-A', [getSortLabel(sortBy)]))
							: __('Sort items')"
						:aria-label="__('Sort items')"
					>
						<svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
							<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6V4m0 2a2 2 0 100 4m0-4a2 2 0 110 4m-6 8a2 2 0 100-4m0 4a2 2 0 110-4m0 4v2m0-6V4m6 6v10m6-2a2 2 0 100-4m0 4a2 2 0 110-4m0 4v2m0-6V4"/>
						</svg>
					</button>

					<!-- Dropdown Menu -->
					<div
						v-if="showSortDropdown"
						@click.stop
						class="absolute end-0 mt-1 w-56 bg-pos-card rounded-lg shadow-xl border border-pos-line z-[9999]"
						style="box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);"
					>
						<div class="py-2">
							<div class="px-3 py-2 text-xs font-semibold text-pos-muted uppercase border-b border-pos-line">
								{{ __('Sort Items') }}
							</div>
							<div class="py-1">
								<!-- Clear Sort -->
								<button
									@click="handleSortToggle(null)"
									:class="[
										'w-full px-3 py-2 text-sm transition-colors flex items-center justify-between group',
										!sortBy ? 'bg-brand-soft text-brand-link' : 'text-pos-fg hover:bg-pos-bg'
									]"
								>
									<span class="flex items-center gap-2.5">
										<svg class="w-4 h-4 text-pos-muted/70 group-hover:text-pos-muted" fill="none" stroke="currentColor" viewBox="0 0 24 24">
											<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/>
										</svg>
										<span>{{ __('No Sorting') }}</span>
									</span>
								</button>

								<div class="h-px bg-pos-bg my-1"></div>

								<!-- Sort Options Loop -->
								<button
									v-for="option in SORT_OPTIONS"
									:key="option.field"
									@click="handleSortToggle(option.field)"
									:class="[
										'w-full px-3 py-2 text-sm transition-colors flex items-center justify-between group',
										sortBy === option.field ? 'bg-brand-soft text-brand-link' : 'text-pos-fg hover:bg-pos-bg'
									]"
								>
									<span class="flex items-center gap-2.5">
										<svg class="w-4 h-4 text-pos-muted/70 group-hover:text-pos-muted" fill="none" stroke="currentColor" viewBox="0 0 24 24">
											<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" :d="option.icon"/>
										</svg>
										<span>{{ option.label }}</span>
									</span>
									<!-- Sort direction icon -->
									<svg
										class="w-5 h-5"
										:class="sortBy === option.field ? 'text-brand-link' : 'text-pos-muted/50'"
										fill="none"
										stroke="currentColor"
										viewBox="0 0 24 24"
									>
										<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" :d="SORT_ICONS[getSortIconState(option.field)]"/>
									</svg>
								</button>
							</div>
						</div>
					</div>
				</div>
			</div>
		</div>
		</Teleport>

		<template v-if="!compact">
		<!-- Initial Loading State - Only for first load -->
		<div v-if="loading && !filteredItems" class="flex-1 flex items-center justify-center p-3">
			<div class="text-center py-8">
				<div class="animate-spin rounded-full h-8 w-8 border-b-2 border-brand mx-auto"></div>
				<p class="mt-3 text-xs text-pos-muted">{{ __('Loading items...') }}</p>
			</div>
		</div>

		<!-- Empty State - Simple, no animation -->
		<div
			v-else-if="(!filteredItems || filteredItems.length === 0)"
			class="flex-1 flex items-center justify-center p-3"
		>
			<div class="text-center py-8">
				<svg
					class="mx-auto h-8 w-8 text-pos-muted/70"
					fill="none"
					stroke="currentColor"
					viewBox="0 0 24 24"
				>
					<path
						stroke-linecap="round"
						stroke-linejoin="round"
						stroke-width="2"
						d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4"
					/>
				</svg>
				<p v-if="searchTerm || selectedItemGroup" class="mt-2 text-xs font-medium text-pos-fg">
					<span v-if="searchTerm && selectedItemGroup">{{ __('No results for {0} in {1}', [searchTerm, selectedItemGroup]) }}</span>
					<span v-else-if="selectedItemGroup">{{ __('No results in {0}', [selectedItemGroup]) }}</span>
					<span v-else>{{ __('No results for {0}', [searchTerm]) }}</span>
				</p>
				<p v-else class="mt-2 text-xs text-pos-muted">{{ __('No items available') }}</p>
			</div>
		</div>

		<!-- Grid View -->
		<div v-if="viewMode === 'grid'" key="grid" class="flex-1 flex flex-col overflow-hidden min-h-0">
			<div
				ref="gridScrollContainer"
				class="flex-1 overflow-y-auto p-1.5 sm:p-3"
				style="min-height: 0;"
			>
				<div class="grid grid-cols-2 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-1.5 sm:gap-2.5">
					<div
						v-for="item in paginatedItems"
						:key="item.item_code"
						@touchstart.passive="getOptimizedClickHandler(item).touchstart"
						@touchmove.passive="getOptimizedClickHandler(item).touchmove"
						@touchend="getOptimizedClickHandler(item).touchend"
						@click="getOptimizedClickHandler(item).click"
						:class="[
							'group relative bg-pos-card border border-pos-line rounded-lg p-1.5 sm:p-2.5 touch-manipulation transition-[border-color,box-shadow] duration-100 cursor-pointer hover:border-brand/50 hover:shadow-md',
						]"
					>
						<!-- Favorite (pin) - small heart, does not add to cart -->
						<button
							type="button"
							@click.stop="toggleFavorite(item.item_code)"
							:class="[
								'absolute -top-1.5 -start-1.5 sm:-top-2 sm:-start-2 rounded-full w-6 h-6 sm:w-7 sm:h-7 flex items-center justify-center z-20 border-2 border-pos-card shadow-md transition-all touch-manipulation',
								isFavorite(item.item_code)
									? 'bg-gold text-gold-fg hover:bg-gold/90 active:scale-95'
									: 'bg-pos-card/90 text-pos-muted/70 hover:text-gold hover:bg-pos-card',
							]"
							:title="isFavorite(item.item_code) ? __('Unpin from favorites') : __('Pin as favorite / frequently used')"
							:aria-label="isFavorite(item.item_code) ? __('Unpin') : __('Pin as favorite')"
						>
							<svg class="w-3.5 h-3.5 sm:w-4 sm:h-4" :class="isFavorite(item.item_code) ? 'fill-current' : ''" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
								<path stroke-linecap="round" stroke-linejoin="round" d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z"/>
							</svg>
						</button>

						<!-- Stock Badge - Tap to select, long press to view warehouse availability -->
						<div
							v-if="item.is_stock_item || item.is_bundle"
							@pointerdown="onLongPressStart(item)"
							@pointerup="onLongPressEnd"
							@pointercancel="clearLongPress"
							@pointerleave="clearLongPress"
							:class="[
								'absolute -top-1.5 -end-1.5 sm:-top-2 sm:-end-2 rounded-md shadow-lg z-10',
								'px-2 sm:px-2.5 py-1 sm:py-1 text-[10px] sm:text-xs font-bold',
								'border-2 border-pos-card cursor-pointer select-none',
								'hover:scale-110 hover:shadow-xl transition-all duration-200',
								getStockStatus((item.actual_qty ?? item.stock_qty ?? 0)).color,
								getStockStatus((item.actual_qty ?? item.stock_qty ?? 0)).textColor
							]"
							:title="__('Check availability in other warehouses')"
						>
							{{ (item.actual_qty ?? item.stock_qty ?? 0) }}
						</div>

						<!-- Item Image -->
						<div class="relative aspect-square bg-pos-bg rounded-md mb-1.5 sm:mb-2 overflow-hidden">
							<!-- Image with conditional blur on hover -->
							<div :class="[
								'w-full h-full transition-all duration-300',
								(item.is_stock_item || item.is_bundle) && (item.actual_qty ?? item.stock_qty ?? 0) <= 0 ? 'group-hover:blur-sm group-hover:brightness-75' : ''
							]">
								<LazyImage
									v-if="item.image"
									:src="item.image"
									:alt="item.item_name"
									container-class="relative w-full h-full"
									img-class="w-full h-full object-cover"
									root-margin="100px"
								>
									<template #error>
										<svg
											class="h-8 w-8 sm:h-10 sm:w-10 text-pos-muted/50"
											fill="none"
											stroke="currentColor"
											viewBox="0 0 24 24"
										>
											<path
												stroke-linecap="round"
												stroke-linejoin="round"
												stroke-width="2"
												d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"
											/>
										</svg>
									</template>
								</LazyImage>
								<div v-else class="w-full h-full flex items-center justify-center">
									<svg
										class="h-8 w-8 sm:h-10 sm:w-10 text-pos-muted/50"
										fill="none"
										stroke="currentColor"
										viewBox="0 0 24 24"
									>
										<path
											stroke-linecap="round"
											stroke-linejoin="round"
											stroke-width="2"
											d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"
										/>
									</svg>
								</div>
							</div>

							<!-- Info Icon Overlay - Tap to select, long press to show warehouse availability -->
							<div
								v-if="(item.is_stock_item || item.is_bundle) && (item.actual_qty ?? item.stock_qty ?? 0) <= 0"
								@pointerdown="onLongPressStart(item)"
								@pointerup="onLongPressEnd"
								@pointercancel="clearLongPress"
								@pointerleave="clearLongPress"
								class="absolute inset-0 flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity duration-300 z-10 cursor-pointer select-none"
								:title="__('Check availability in other warehouses')"
							>
								<div class="p-2.5 bg-pos-card/80 backdrop-blur-sm rounded-full pointer-events-none">
									<svg class="w-6 h-6 sm:w-7 sm:h-7 text-brand-link" fill="currentColor" viewBox="0 0 20 20">
										<path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clip-rule="evenodd" />
									</svg>
								</div>
							</div>
						</div>

						<!-- Item Details -->
						<div class="min-w-0">
							<!-- Name: up to two lines (fixed height keeps cards aligned), full name on hover -->
							<h3
								class="text-xs sm:text-sm font-bold text-pos-fg line-clamp-2 leading-snug min-h-[2.75em] mb-1"
								:title="item.item_name"
							>
								{{ item.item_name }}
							</h3>
							<p class="flex items-baseline gap-1 leading-tight min-w-0">
									<span class="text-sm sm:text-base font-bold text-brand-link tabular-nums">{{ formatCurrency(item.rate || item.price_list_rate || 0) }}</span>
									<span class="text-[10px] sm:text-xs text-pos-muted truncate">/ {{ item.uom || item.stock_uom || __('Nos', null, 'UOM') }}</span>
							</p>
						</div>
					</div>
				</div>

				<!-- End-of-list marker: loads the next batch when it comes into view
				     (works with touch, wheel and keyboard alike) -->
				<div ref="gridSentinel" class="h-px" aria-hidden="true"></div>

				<!-- Loading More Indicator for Grid View -->
				<div v-if="loadingMore" class="flex justify-center items-center py-4">
					<div class="animate-spin rounded-full h-6 w-6 border-b-2 border-brand"></div>
					<p class="ms-2 text-xs text-pos-muted">{{ __('Loading more items...') }}</p>
				</div>

				<!-- End of Results Indicator - Only show when every item is rendered -->
				<div v-else-if="!hasMore && filteredItems.length > 0 && !searchTerm && allItemsRendered" class="flex justify-center items-center py-3">
					<p class="text-xs text-pos-muted/70">{{ __('All items loaded') }}</p>
				</div>

				<!-- Search Results Count -->
				<div v-else-if="searchTerm && filteredItems.length > 0" class="flex justify-center items-center py-3">
					<p class="text-xs text-pos-muted">{{ __('{0} items found', [filteredItems.length]) }}</p>
				</div>
			</div>
		</div>

		<!-- Table View -->
		<div v-if="viewMode === 'list'" key="list" class="flex-1 flex flex-col overflow-hidden min-h-0">
			<div
				ref="listScrollContainer"
				class="flex-1 overflow-x-auto overflow-y-auto"
				style="min-height: 0;"
			>
				<table v-if="paginatedItems.length > 0" class="min-w-full divide-y divide-pos-line">
					<thead class="bg-pos-bg sticky top-0 z-10">
						<tr>
							<th scope="col" class="px-2 sm:px-3 py-2 sm:py-2.5 text-start text-[10px] sm:text-xs font-semibold text-pos-fg uppercase tracking-wider bg-pos-bg border-b-2 border-pos-line sticky top-0 z-10 w-[50px] sm:w-[60px]">{{ __('Image') }}</th>
							<th scope="col" class="px-2 sm:px-3 py-2 sm:py-2.5 text-start text-[10px] sm:text-xs font-semibold text-pos-fg uppercase tracking-wider bg-pos-bg border-b-2 border-pos-line sticky top-0 z-10 max-w-[120px] sm:max-w-[180px] md:max-w-[200px]">{{ __('Name') }}</th>
							<th scope="col" class="px-2 sm:px-3 py-2 sm:py-2.5 text-start text-[10px] sm:text-xs font-semibold text-pos-fg uppercase tracking-wider bg-pos-bg border-b-2 border-pos-line sticky top-0 z-10 w-[70px] sm:w-[100px]">{{ __('Rate') }}</th>
							<th scope="col" class="px-2 sm:px-3 py-2 sm:py-2.5 text-start text-[10px] sm:text-xs font-semibold text-pos-fg uppercase tracking-wider bg-pos-bg border-b-2 border-pos-line sticky top-0 z-10 w-[70px] sm:w-[100px]">{{ __('Qty') }}</th>
							<th scope="col" class="hidden md:table-cell px-2 sm:px-3 py-2 sm:py-2.5 text-start text-[10px] sm:text-xs font-semibold text-pos-fg uppercase tracking-wider bg-pos-bg border-b-2 border-pos-line sticky top-0 z-10 md:w-[80px]">{{ __('UOM') }}</th>
						</tr>
					</thead>
					<tbody class="bg-pos-card divide-y divide-pos-line">
						<tr
							v-for="item in paginatedItems"
							:key="item.item_code"
							@touchstart.passive="getOptimizedClickHandler(item).touchstart"
							@touchmove.passive="getOptimizedClickHandler(item).touchmove"
							@touchend="getOptimizedClickHandler(item).touchend"
							@click="getOptimizedClickHandler(item).click"
							class="group cursor-pointer hover:bg-brand-soft hover:shadow-md transition-[background-color,box-shadow] duration-100 touch-manipulation active:bg-brand-soft"
						>
							<td class="px-2 sm:px-3 py-2 whitespace-nowrap w-[50px] sm:w-[60px]">
								<div class="w-8 h-8 sm:w-10 sm:h-10 bg-pos-bg rounded flex items-center justify-center overflow-hidden">
									<LazyImage
										v-if="item.image"
										:src="item.image"
										:alt="item.item_name"
										container-class="relative w-full h-full"
										img-class="w-full h-full object-cover"
										root-margin="100px"
									>
										<template #error>
											<svg class="h-4 w-4 sm:h-5 sm:w-5 text-pos-muted/50" fill="none" stroke="currentColor" viewBox="0 0 24 24">
												<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
											</svg>
										</template>
									</LazyImage>
									<svg v-else class="h-4 w-4 sm:h-5 sm:w-5 text-pos-muted/50" fill="none" stroke="currentColor" viewBox="0 0 24 24">
										<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
									</svg>
								</div>
							</td>
							<td class="px-2 sm:px-3 py-2 max-w-[120px] sm:max-w-[180px] md:max-w-[200px]">
								<div class="flex items-center gap-1 min-w-0">
									<button
										type="button"
										@click.stop="toggleFavorite(item.item_code)"
										:class="[
											'flex-shrink-0 w-6 h-6 rounded-full flex items-center justify-center transition-all touch-manipulation',
											isFavorite(item.item_code)
												? 'text-danger hover:text-danger bg-danger-soft'
												: 'text-pos-muted/70 hover:text-danger/80 hover:bg-pos-bg',
										]"
										:title="isFavorite(item.item_code) ? __('Unpin from favorites') : __('Pin as favorite')"
										:aria-label="isFavorite(item.item_code) ? __('Unpin') : __('Pin as favorite')"
									>
										<svg class="w-3.5 h-3.5" :class="isFavorite(item.item_code) ? 'fill-current' : ''" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
											<path stroke-linecap="round" stroke-linejoin="round" d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z"/>
										</svg>
									</button>
									<div class="text-sm sm:text-base font-semibold text-pos-fg truncate min-w-0" :title="item.item_name">
										{{ item.item_name }}
									</div>
								</div>
							</td>
							<td class="px-2 sm:px-3 py-2 whitespace-nowrap w-[70px] sm:w-[100px]">
								<div class="text-sm sm:text-base font-bold text-brand-link tabular-nums">{{ formatCurrency(item.rate || item.price_list_rate || 0) }}</div>
							</td>
							<td class="px-2 sm:px-3 py-2 whitespace-nowrap w-[70px] sm:w-[100px]">
								<!-- Stock Badge - Tap to select, long press to view warehouse availability -->
								<div
									v-if="item.is_stock_item || item.is_bundle"
									@pointerdown="onLongPressStart(item)"
									@pointerup="onLongPressEnd"
									@pointercancel="clearLongPress"
									@pointerleave="clearLongPress"
									:class="[
										'inline-block px-1.5 sm:px-3 py-0.5 sm:py-1.5 rounded-md shadow-sm',
										'text-[10px] sm:text-sm font-bold cursor-pointer select-none',
										'hover:scale-105 hover:shadow-md transition-all duration-200',
										getStockStatus((item.actual_qty ?? item.stock_qty ?? 0)).color,
										getStockStatus((item.actual_qty ?? item.stock_qty ?? 0)).textColor
									]"
									:title="__('Check availability in other warehouses')"
								>
									{{ (item.actual_qty ?? item.stock_qty ?? 0) }}
								</div>
								<span
									v-else
									class="text-xs sm:text-sm text-pos-muted/70 italic"
								>
									{{ __('N/A') }}
								</span>
							</td>
							<td class="hidden md:table-cell px-2 sm:px-3 py-2 whitespace-nowrap md:w-[80px]">
								<div class="text-xs sm:text-sm text-pos-muted">{{ item.uom || item.stock_uom || __('Nos', null, 'UOM') }}</div>
							</td>
						</tr>
						<!-- Loading More Indicator Row -->
						<tr v-if="loadingMore">
							<td colspan="6" class="px-2 sm:px-3 py-4 text-center bg-pos-card">
								<div class="flex justify-center items-center">
									<div class="animate-spin rounded-full h-6 w-6 border-b-2 border-brand"></div>
									<p class="ms-2 text-xs text-pos-muted">{{ __('Loading more items...') }}</p>
								</div>
							</td>
						</tr>

						<!-- End of Results Indicator Row - Only show when every item is rendered -->
						<tr v-else-if="!hasMore && filteredItems.length > 0 && !searchTerm && allItemsRendered">
							<td colspan="6" class="px-2 sm:px-3 py-3 text-center bg-pos-card">
								<p class="text-xs text-pos-muted/70">{{ __('All items loaded') }}</p>
							</td>
						</tr>

						<!-- Search Results Count Row -->
						<tr v-else-if="searchTerm && filteredItems.length > 0">
							<td colspan="6" class="px-2 sm:px-3 py-3 text-center bg-pos-card">
								<p class="text-xs text-pos-muted">{{ __('{0} items found', [filteredItems.length]) }}</p>
							</td>
						</tr>
					</tbody>
				</table>
				<div ref="listSentinel" class="h-px" aria-hidden="true"></div>
			</div>
		</div>
	</template>
	</div>

	<!-- Warehouse Availability Dialog -->
	<WarehouseAvailabilityDialog
		v-if="warehouseDialogItem"
		v-model="showWarehouseDialog"
		:item-code="warehouseDialogItem.itemCode"
		:item-name="warehouseDialogItem.itemName"
		:uom="warehouseDialogItem.uom"
		:company="warehouseDialogItem.company"
	/>
</template>

<script setup>
import LazyImage from "@/components/common/LazyImage.vue"
import SelectInput from "@/components/common/SelectInput.vue"
import WarehouseAvailabilityDialog from "@/components/sale/WarehouseAvailabilityDialog.vue"
import { useItemSearchStore } from "@/stores/itemSearch"
import { usePOSSettingsStore } from "@/stores/posSettings"
import { useStock } from "@/composables/useStock"
import { formatCurrency as formatCurrencyUtil } from "@/utils/currency"
import { useToast } from "@/composables/useToast"
import { useFavoriteItems } from "@/composables/useFavoriteItems"
import { playErrorBeep, prepareAudioContext } from "@/utils/sounds"
import { storeToRefs } from "pinia"
import { FeatherIcon } from "frappe-ui"
import { computed, nextTick, onMounted, onUnmounted, ref, watch } from "vue"

// Full screen toggle (stays in sync when the user leaves with Esc/F11)
const isFullscreen = ref(!!document.fullscreenElement)
function syncFullscreen() {
	isFullscreen.value = !!document.fullscreenElement
}
async function toggleFullscreen() {
	try {
		if (document.fullscreenElement) await document.exitFullscreen()
		else await document.documentElement.requestFullscreen()
	} catch (e) {
		console.warn("Full screen not available:", e)
	}
}
document.addEventListener("fullscreenchange", syncFullscreen)
onUnmounted(() => document.removeEventListener("fullscreenchange", syncFullscreen))
import {
	createOptimizedClickHandler,
	throttleRAF,
	addPassiveListener,
	runWhenIdle
} from "@/utils/lowEndOptimizations"

const props = defineProps({
	posProfile: String,
	cartItems: {
		type: Array,
		default: () => [],
	},
	currency: {
		type: String,
		default: "USD",
	},
	compact: {
		type: Boolean,
		default: false,
	},
	// Price list selector (moved here from the removed top bar)
	priceLists: {
		type: Array,
		default: () => [],
	},
	selectedPriceList: {
		type: String,
		default: null,
	},
	hasMultiplePriceLists: {
		type: Boolean,
		default: false,
	},
})

const emit = defineEmits(["item-selected", "price-list-change"])

const priceListOptions = computed(() =>
	props.priceLists.map((pl) => ({ value: pl.price_list, label: pl.price_list })),
)

// Use composables
const { getStockStatus } = useStock()
const settingsStore = usePOSSettingsStore()
const { showError, showWarning } = useToast()
const { isFavorite, toggleFavorite, favoriteItemCodes } = useFavoriteItems()

// Use Pinia store
const itemStore = useItemSearchStore()
const {
	filteredItems,
	searchTerm,
	selectedItemGroup,
	itemGroups,
	loading,
	loadingMore,
	hasMore,
	cacheSyncing,
	cacheStats,
	sortBy,
	sortOrder,
} = storeToRefs(itemStore)

// Item group dropdown options ("" = all items)
const itemGroupOptions = computed(() => [
	{ value: "", label: __("كل المجموعات") },
	...(itemGroups.value || []).map((group) => ({ value: group.item_group, label: __(group.item_group) })),
])

// Local state
const viewMode = ref("grid")
const lastKeyTime = ref(0)
const barcodeBuffer = ref("")
const searchInputRef = ref(null)
// Barcode-only input: always ready for scanner, clears automatically after scan
const barcodeInputValue = ref("")
const barcodeInputRef = ref(null)
// Scanner and Auto-Add ON by default for fast selling: scan → item goes straight to cart
const scannerEnabled = ref(true)
const autoAddEnabled = ref(true)
const itemThreshold = ref(Number.MAX_SAFE_INTEGER) // Disable auto-switch; keep cards as default
const userManuallySetView = ref(false) // Track if user manually changed view mode
const scannerInputDetected = ref(false) // Track if current input is from scanner
const autoSearchTimer = ref(null) // Timer for auto-search when typing stops
const lastAutoSwitchCount = ref(0)
const lastFilterSignature = ref("")
const showSortDropdown = ref(false) // Sort dropdown visibility

// Warehouse availability dialog state
const showWarehouseDialog = ref(false)
const warehouseDialogItem = ref(null)

// Infinite scroll refs
const gridScrollContainer = ref(null)
const listScrollContainer = ref(null)

// Store scroll listener cleanup functions
const scrollCleanupFns = ref([])

// Progressive rendering: show a batch, render the next batch when scrolling near the bottom
const RENDER_BATCH_SIZE = 40
const visibleCount = ref(RENDER_BATCH_SIZE)

// Sorted so favorites (pinned) appear first
const sortedFilteredItems = computed(() => {
	const list = filteredItems.value || []
	const fav = favoriteItemCodes.value
	if (!fav || typeof fav.has !== "function") return list
	return [...list].sort((a, b) => (fav.has(b.item_code) ? 1 : 0) - (fav.has(a.item_code) ? 1 : 0))
})

// Rendered items (uses sorted list so favorites show first)
const paginatedItems = computed(() => {
	if (!sortedFilteredItems.value.length) return []
	return sortedFilteredItems.value.slice(0, visibleCount.value)
})

const allItemsRendered = computed(() => visibleCount.value >= sortedFilteredItems.value.length)

// Large screens: if the rendered batch doesn't fill the container there is no scroll event,
// so keep rendering batches until it scrolls or everything is shown
watch(
	() => paginatedItems.value.length,
	async () => {
		await nextTick()
		const container = viewMode.value === "grid" ? gridScrollContainer.value : listScrollContainer.value
		if (container && !allItemsRendered.value && container.scrollHeight <= container.clientHeight) {
			visibleCount.value += RENDER_BATCH_SIZE
		}
	},
)

function resetVisibleItems() {
	visibleCount.value = RENDER_BATCH_SIZE
	const container = viewMode.value === "grid" ? gridScrollContainer.value : listScrollContainer.value
	if (container) container.scrollTop = 0
}

const SEARCH_PLACEHOLDERS = Object.freeze({
	auto: __("Auto-Add ON - Type or scan barcode"),
	scanner: __("Scanner ON - Enable Auto for automatic addition"),
	default: __("Search by item code, name or scan barcode"),
})
const BARCODE_PLACEHOLDER = __("Scan barcode")
const MANUAL_PLACEHOLDER = __("Search by name or code")

// Sort configuration
const SORT_OPTIONS = Object.freeze([
	{
		field: 'name',
		label: __('Name'),
		icon: 'M7 21h10a2 2 0 002-2V9.414a1 1 0 00-.293-.707l-5.414-5.414A1 1 0 0012.586 3H7a2 2 0 00-2 2v14a2 2 0 002 2z'
	},
	{
		field: 'quantity',
		label: __('Quantity'),
		icon: 'M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4'
	},
	{
		field: 'item_group',
		label: __('Item Group'),
		icon: 'M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10'
	},
	{
		field: 'price',
		label: __('Price'),
		icon: 'M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z'
	},
	{
		field: 'item_code',
		label: __('Item Code'),
		icon: 'M7 20l4-16m2 16l4-16M6 9h14M4 15h14'
	}
])

const SORT_ICONS = Object.freeze({
	ascending: 'M3 4h13M3 8h9m-9 4h6m4 0l4-4m0 0l4 4m-4-4v12',
	descending: 'M3 4h13M3 8h9m-9 4h9m5-4v12m0 0l-4-4m4 4l4-4',
	inactive: 'M7 16V4m0 0L3 8m4-4l4 4m6 0v12m0 0l4-4m-4 4l-4-4'
})

const searchMode = computed(() => {
	if (autoAddEnabled.value) {
		return "auto"
	}

	if (scannerEnabled.value) {
		return "scanner"
	}

	return "default"
})

const searchPlaceholder = computed(() => SEARCH_PLACEHOLDERS[searchMode.value])

// Watch for cart items and pos profile changes (optimized - uses length + hash instead of deep watch)
// Tracks: length, item_code, quantity, and amount to detect all cart changes including array replacements
watch(
	() =>
		`${props.cartItems.length}-${props.cartItems.map((i) => `${i.item_code}:${i.quantity || 0}:${i.amount || 0}`).join("|")}`,
	() => {
		itemStore.setCartItems(props.cartItems)
	},
	{ immediate: true, flush: 'sync' }, // Synchronous to ensure immediate stock updates
)

watch(
	() => props.posProfile,
	(newProfile) => {
		if (newProfile) {
			itemStore.setPosProfile(newProfile)
		}
	},
	{ immediate: true },
)

// Back to the top when filtered items meaningfully change
watch(
	filteredItems,
	(newItems) => {
		if (!newItems) return

		const itemCount = newItems.length
		const firstCode = itemCount > 0 ? newItems[0]?.item_code || "" : ""
		const lastCode =
			itemCount > 0 ? newItems[itemCount - 1]?.item_code || "" : ""
		const middleIndex = itemCount > 2 ? Math.floor(itemCount / 2) : -1
		const middleCode =
			middleIndex >= 0 ? newItems[middleIndex]?.item_code || "" : ""
		const signature = `${itemCount}|${firstCode}|${middleCode}|${lastCode}`

		if (signature !== lastFilterSignature.value) {
			resetVisibleItems()
			lastFilterSignature.value = signature
		}

		// Only auto-switch if user hasn't manually set a preference
		// and we're in grid view with many items
		if (
			!userManuallySetView.value &&
			viewMode.value === "grid" &&
			itemCount > itemThreshold.value
		) {
			if (lastAutoSwitchCount.value !== itemCount) {
				viewMode.value = "list"
				lastAutoSwitchCount.value = itemCount
			}
		} else if (itemCount <= itemThreshold.value) {
			lastAutoSwitchCount.value = 0
		}
	},
	{ immediate: false },
)

// Throttle scroll handler for better performance
let scrollTimeout = null

// Optimized scroll handler using RAF throttling
const handleScrollRAF = throttleRAF((event) => {
	const container = event.target
	const scrollPosition = container.scrollTop + container.clientHeight
	const scrollHeight = container.scrollHeight
	const threshold = 200

	const nearBottom = scrollHeight - scrollPosition < threshold

	// Render the next batch of already-loaded items first
	if (nearBottom && !allItemsRendered.value) {
		visibleCount.value += RENDER_BATCH_SIZE
		return
	}

	const isSearching = searchTerm.value && searchTerm.value.trim().length > 0

	if (
		!isSearching &&
		scrollHeight - scrollPosition < threshold &&
		hasMore.value &&
		!loadingMore.value &&
		!loading.value
	) {
		// Use runWhenIdle to load more items without blocking scroll
		runWhenIdle(() => {
			itemStore.loadMoreItems()
		}, { timeout: 1000 })
	}
})

function handleScroll(event) {
	handleScrollRAF(event)
}

// ── Load-more by visibility (IntersectionObserver) ──
// The scroll-position check above relies on a scroll event landing near the
// bottom; touch momentum scrolling can end without one, so nothing loaded.
// Watching an end-of-list marker covers every input method.
const gridSentinel = ref(null)
const listSentinel = ref(null)
const sentinelVisible = ref(false)
let sentinelObserver = null

function loadNextBatch() {
	if (!allItemsRendered.value) {
		visibleCount.value += RENDER_BATCH_SIZE
		return
	}
	const isSearching = searchTerm.value && searchTerm.value.trim().length > 0
	if (!isSearching && hasMore.value && !loadingMore.value && !loading.value) {
		itemStore.loadMoreItems()
	}
}

function observeSentinel() {
	sentinelObserver?.disconnect()
	sentinelVisible.value = false
	if (typeof IntersectionObserver === "undefined") return
	const grid = viewMode.value === "grid"
	const root = grid ? gridScrollContainer.value : listScrollContainer.value
	const target = grid ? gridSentinel.value : listSentinel.value
	if (!root || !target) return
	sentinelObserver = new IntersectionObserver(
		(entries) => {
			sentinelVisible.value = entries.some((e) => e.isIntersecting)
			if (sentinelVisible.value) loadNextBatch()
		},
		{ root, rootMargin: "0px 0px 300px 0px" },
	)
	sentinelObserver.observe(target)
}

// The marker can stay in view after a batch arrives (short batch / tall screen):
// the observer won't fire again, so keep going while it is visible.
watch(
	() => [paginatedItems.value.length, loadingMore.value, loading.value, hasMore.value],
	async () => {
		await nextTick()
		if (sentinelVisible.value) loadNextBatch()
	},
)
// Re-attach whenever the marker element changes (mount, grid/list switch,
// leaving "cart only" mode).
watch([gridSentinel, listSentinel], () => observeSentinel(), { flush: "post" })
onMounted(() => nextTick(observeSentinel))
onUnmounted(() => sentinelObserver?.disconnect())

onMounted(() => {
	// Items are now loaded automatically by setPosProfile() in the watcher
	// This ensures item group filters are loaded BEFORE fetching items

	// Add passive scroll listeners for better performance
	// Only bind to the currently active view
	if (viewMode.value === 'grid' && gridScrollContainer.value) {
		const cleanup = addPassiveListener(
			gridScrollContainer.value,
			'scroll',
			handleScroll,
			{ passive: true }
		)
		scrollCleanupFns.value.push(cleanup)
	} else if (viewMode.value === 'list' && listScrollContainer.value) {
		const cleanup = addPassiveListener(
			listScrollContainer.value,
			'scroll',
			handleScroll,
			{ passive: true }
		)
		scrollCleanupFns.value.push(cleanup)
	}

	// Add click outside listener for sort dropdown
	document.addEventListener('click', handleClickOutside)

	// Keep barcode input focused so scanner is always ready
	nextTick(() => {
		const input = barcodeInputRef.value || document.getElementById("item-search")
		if (input) input.focus()
	})
})

onUnmounted(() => {
	// Cleanup background sync when component unmounts
	itemStore.cleanup()

	// Clear scroll timeout
	if (scrollTimeout) {
		clearTimeout(scrollTimeout)
		scrollTimeout = null
	}

	// Cleanup passive listeners
	scrollCleanupFns.value.forEach(cleanup => cleanup())
	scrollCleanupFns.value = []

	// Clear handlers and timers
	optimizedClickHandlers.clear()
	clearLongPress()

	// Remove click outside listener for sort dropdown
	document.removeEventListener('click', handleClickOutside)
})

// Barcode input: Enter → search, add, then clear barcode field (scanner detection kept)
async function handleBarcodeKeyDown(event) {
	const currentTime = Date.now()
	const timeDiff = currentTime - lastKeyTime.value

	if (event.key === "Enter") {
		event.preventDefault()
		await prepareAudioContext()
		const barcode = barcodeInputValue.value.trim()
		if (barcode) {
			handleBarcodeSearchWithValue(barcode, true, { clearBarcode: true, clearManual: false })
		}
		barcodeBuffer.value = ""
		scannerInputDetected.value = false
		lastKeyTime.value = currentTime
		return
	}

	if (
		timeDiff < 50 &&
		event.key.length === 1 &&
		barcodeBuffer.value.length > 0
	) {
		barcodeBuffer.value += event.key
		scannerInputDetected.value = true
	} else if (event.key.length === 1) {
		barcodeBuffer.value = event.key
		scannerInputDetected.value = false
	}
	lastKeyTime.value = currentTime
}

// Manual search: filter only, no add to cart on Enter (user adds by clicking item from list)
function handleManualKeyDown(event) {
	if (event.key === "Enter") {
		event.preventDefault()
		// Do not add to cart from manual search — only filtering
	}
}

// Handle search input: filter list only (no auto-add to cart)
function handleSearchInput(event) {
	const value = event.target.value
	itemStore.setSearchTerm(value)
	// No timer, no auto-add — manual search is for filtering only; user adds by clicking item
	if (autoSearchTimer.value) {
		clearTimeout(autoSearchTimer.value)
		autoSearchTimer.value = null
	}
}

// Manual search: click does not clear (user is typing; clear only via backspace or clear icon)
function handleSearchClick() {
	// Do not auto-clear manual search - user writes there
}

function clearManualSearch() {
	itemStore.clearSearch()
	nextTick(() => {
		const input = searchInputRef.value || document.getElementById("item-search-manual")
		if (input) input.focus()
	})
}

// Keep barcode ready for scanner: refocus only when focus left to non-input (e.g. middle of screen)
// Never steal focus from the manual search input so user can type there
const SEARCH_REFOCUS_DELAY_MS = 120

function handleSearchBlur(event) {
	const relatedTarget = event?.relatedTarget
	const manualInput = searchInputRef.value || document.getElementById("item-search-manual")
	// If focus is moving to the manual search input, do nothing - let user type there
	if (relatedTarget && manualInput && (relatedTarget === manualInput || manualInput.contains(relatedTarget))) return

	setTimeout(() => {
		const barcodeInput = barcodeInputRef.value || document.getElementById("item-search")
		if (!barcodeInput) return
		const active = document.activeElement
		if (active === barcodeInput) return
		// Don't steal focus from manual search or any input/button/dialog
		if (active === manualInput) return
		if (active && (active.tagName === "INPUT" || active.tagName === "TEXTAREA" || active.tagName === "SELECT" || active.tagName === "BUTTON" || active.isContentEditable)) return
		if (active && active.closest?.("[role='dialog']")) return
		barcodeInput.focus()
	}, SEARCH_REFOCUS_DELAY_MS)
}

// Create optimized click handlers for better touch response
const optimizedClickHandlers = new Map()

function getOptimizedClickHandler(item) {
	const key = item.item_code
	if (!optimizedClickHandlers.has(key)) {
		const handler = createOptimizedClickHandler(() => {
			handleItemClick(item.item_code)
		}, {
			feedback: true
		})
		optimizedClickHandlers.set(key, handler)
	}
	return optimizedClickHandlers.get(key)
}

// Long press handler for stock badge/info icon
// Short tap = select item (with validation), Long press = show warehouse availability
let longPressTimer = null
let longPressItem = null
let longPressTriggered = false
let itemHandledByLongPress = false // Flag to prevent double handling

function onLongPressStart(item) {
	clearTimeout(longPressTimer)
	longPressItem = item
	longPressTriggered = false
	longPressTimer = setTimeout(() => {
		longPressTriggered = true
		itemHandledByLongPress = true
		showWarehouseAvailability(item)
	}, 500)
}

function onLongPressEnd() {
	clearTimeout(longPressTimer)
	// If not a long press, trigger item selection
	if (!longPressTriggered && longPressItem) {
		itemHandledByLongPress = true
		selectItem(longPressItem)
	}
	longPressTimer = null
	longPressItem = null
	longPressTriggered = false
}

function clearLongPress() {
	clearTimeout(longPressTimer)
	longPressTimer = null
	longPressItem = null
	longPressTriggered = false
}

/**
 * Validates stock and emits item-selected if valid
 * @param {Object} item - Item to select
 * @param {boolean} autoAdd - Auto-add flag for barcode scanning
 * @returns {boolean} - True if item was emitted, false if blocked
 */
function selectItem(item, autoAdd = false) {
	// Strict validation: item must exist and have item_code
	if (!item?.item_code) {
		console.warn("selectItem called with invalid item:", item)
		return false
	}

	// Skip stock validation for: variants (template), serial items, batch items (they have own validation)
	const skipValidation = item.has_variants || item.has_serial_no || item.has_batch_no
	const isStockTracked = item.is_stock_item || item.is_bundle
	const qty = Math.floor(item.actual_qty ?? item.stock_qty ?? 0)

	if (!skipValidation && isStockTracked && qty <= 0 && settingsStore.shouldEnforceStockValidation()) {
		showError(item.is_bundle
			? __('"{0}" cannot be added to cart. Bundle is out of stock. Allow Negative Stock is disabled.', [item.item_name])
			: __('"{0}" cannot be added to cart. Item is out of stock. Allow Negative Stock is disabled.', [item.item_name]))
		return false
	}

	emit("item-selected", item, autoAdd)
	return true
}

function handleItemClick(itemCode) {
	// Skip if already handled by long press handler (prevents double-add)
	if (itemHandledByLongPress) {
		itemHandledByLongPress = false
		return
	}
	const item = filteredItems.value.find(i => i.item_code === itemCode)
	selectItem(item)
}

/**
 * Run barcode/search and optionally add to cart.
 * @param {string} value - Barcode or search term
 * @param {boolean} forceAutoAdd - Add to cart on single match
 * @param {{ clearBarcode?: boolean, clearManual?: boolean }} options - clearBarcode: clear barcode input after (scanner). clearManual: clear store search (manual) after.
 */
async function handleBarcodeSearchWithValue(value, forceAutoAdd = false, options = {}) {
	const { clearBarcode = false, clearManual = false } = options
	const barcode = String(value || "").trim()
	if (!barcode) return

	const shouldAutoAdd =
		forceAutoAdd || (scannerEnabled.value && autoAddEnabled.value)

	// When from barcode field → focus barcode. When from manual search → keep focus in manual search (don’t leave the box).
	function focusAfterAction() {
		nextTick(() => {
			if (clearBarcode) {
				const input = barcodeInputRef.value || document.getElementById("item-search")
				if (input) input.focus()
			} else {
				const input = searchInputRef.value || document.getElementById("item-search-manual")
				if (input) input.focus()
			}
		})
	}

	try {
		const item = await itemStore.searchByBarcode(barcode)
		// Strict validation: item must have item_code to be considered valid
		if (item?.item_code) {
			if (selectItem(item, shouldAutoAdd)) {
				if (clearBarcode) barcodeInputValue.value = ""
				if (clearManual) itemStore.clearSearch()
				focusAfterAction()
			}
			return
		}
		// Item not found (null or no item_code) - will fall through to filteredItems check
	} catch (error) {
		console.error("Barcode API error:", error)
	}

	// Fallback: API didn't find item, try local filteredItems (exactly 1 match)
	if (filteredItems.value.length === 1) {
		if (selectItem(filteredItems.value[0], shouldAutoAdd)) {
			if (clearBarcode) barcodeInputValue.value = ""
			if (clearManual) itemStore.clearSearch()
			focusAfterAction()
		}
		return
	}

	// No item was added — play error beep regardless of filteredItems count
	playErrorBeep()

	if (filteredItems.value.length === 0) {
		showWarning(__('Item Not Found: No item found with barcode: {0}', [barcode]))
		if (clearBarcode) barcodeInputValue.value = ""
		if (clearManual) itemStore.clearSearch()
		// From manual search: keep focus in search box even when item not found
		focusAfterAction()
	} else {
		if (shouldAutoAdd) {
			showWarning(__('Multiple Items Found: {0} items match barcode. Please refine search.', [filteredItems.value.length]))
		} else {
			showWarning(__('Multiple Items Found: {0} items match. Please select one.', [filteredItems.value.length]))
		}
		if (clearBarcode) barcodeInputValue.value = ""
		focusAfterAction()
	}
}

function toggleBarcodeScanner() {
	scannerEnabled.value = !scannerEnabled.value

	// Disable auto-add when scanner is disabled
	if (!scannerEnabled.value) {
		autoAddEnabled.value = false
	}

	if (scannerEnabled.value) {
		const input = barcodeInputRef.value || document.getElementById("item-search")
		if (input) input.focus()
	}
}

function toggleAutoAdd() {
	// Auto-add works independently - no need for scanner mode
	autoAddEnabled.value = !autoAddEnabled.value

	// Auto-enable scanner mode when auto-add is enabled
	if (autoAddEnabled.value && !scannerEnabled.value) {
		scannerEnabled.value = true
	}

	// Clear any pending timer when toggling off
	if (!autoAddEnabled.value && autoSearchTimer.value) {
		clearTimeout(autoSearchTimer.value)
		autoSearchTimer.value = null
	}

	if (autoAddEnabled.value) {
		const input = barcodeInputRef.value || document.getElementById("item-search")
		if (input) input.focus()
	}
}

function formatCurrency(amount) {
	return formatCurrencyUtil(Number.parseFloat(amount || 0), props.currency)
}

// Show warehouse availability dialog
function showWarehouseAvailability(item) {
	if (!settingsStore.allowStockLookup) return
	warehouseDialogItem.value = {
		itemCode: item.item_code,
		itemName: item.item_name,
		uom: item.uom || item.stock_uom || 'Nos',
		company: settingsStore.company
	}
	showWarehouseDialog.value = true
}

// Expose methods for parent component
defineExpose({
	loadItems: () => itemStore.loadAllItems(props.posProfile),
	loadItemGroups: () => itemStore.loadItemGroups(),
	loadMoreItems: () => itemStore.loadMoreItems(),
	focusBarcode: () => {
		const input = barcodeInputRef.value || document.getElementById("item-search")
		console.log('focusBarcode called, input:', input, 'activeElement:', document.activeElement)
		if (input) input.focus()
	},
})

// Watch for view mode changes and rebind scroll listeners
watch(viewMode, async () => {
	// Wait for DOM to update
	await nextTick()

	// Clean up existing listeners
	scrollCleanupFns.value.forEach(cleanup => cleanup())
	scrollCleanupFns.value = []

	// Rebind listeners to the new active container
	if (viewMode.value === 'grid' && gridScrollContainer.value) {
		const cleanup = addPassiveListener(
			gridScrollContainer.value,
			'scroll',
			handleScroll,
			{ passive: true }
		)
		scrollCleanupFns.value.push(cleanup)
	} else if (viewMode.value === 'list' && listScrollContainer.value) {
		const cleanup = addPassiveListener(
			listScrollContainer.value,
			'scroll',
			handleScroll,
			{ passive: true }
		)
		scrollCleanupFns.value.push(cleanup)
	}
})

// View mode functions
function setViewMode(mode) {
	viewMode.value = mode
	userManuallySetView.value = true
}

// Sort dropdown functions
function toggleSortDropdown() {
	showSortDropdown.value = !showSortDropdown.value
}

function handleSortToggle(field) {
	if (!field) {
		// Clear sorting
		itemStore.clearSortFilter()
		showSortDropdown.value = false
		return
	}

	// If clicking the same field, toggle between asc/desc
	if (sortBy.value === field) {
		const newOrder = sortOrder.value === 'asc' ? 'desc' : 'asc'
		itemStore.setSortFilter(field, newOrder)
	} else {
		// New field - start with ascending
		itemStore.setSortFilter(field, 'asc')
	}
}

function getSortLabel(sortByValue) {
	const option = SORT_OPTIONS.find(opt => opt.field === sortByValue)
	return option?.label || sortByValue
}

function getSortIconState(field) {
	if (sortBy.value !== field) return 'inactive'
	return sortOrder.value === 'asc' ? 'ascending' : 'descending'
}

// Close dropdown when clicking outside
function handleClickOutside(event) {
	if (showSortDropdown.value) {
		const dropdown = event.target.closest('.relative')
		if (!dropdown || !dropdown.querySelector('button[data-sort-button]')?.contains(event.target)) {
			showSortDropdown.value = false
		}
	}
}

// Check if an item can be added to cart based on stock
</script>

<style scoped>
/* Hide scrollbar for Chrome, Safari and Opera */
.scrollbar-hide::-webkit-scrollbar {
    display: none;
}

/* Hide scrollbar for IE, Edge and Firefox */
.scrollbar-hide {
    -ms-overflow-style: none;  /* IE and Edge */
    scrollbar-width: none;  /* Firefox */
}

/* Performance optimizations for low-end devices */
[class*="grid-cols-"] > div {
	/* Tell browser which properties will change */
	will-change: opacity;
	/* Use GPU acceleration for transforms */
	transform: translateZ(0);
	/* Optimize for speed over quality */
	backface-visibility: hidden;
}

/* Optimize scroll containers */
.overflow-y-auto, .overflow-x-auto {
	/* Enable smooth scrolling with GPU acceleration */
	-webkit-overflow-scrolling: touch;
	/* Create stacking context for better compositing */
	transform: translateZ(0);
	will-change: scroll-position;
}

/* Reduce paint areas */
.relative {
	/* Isolate paint regions */
	isolation: isolate;
}

/* Optimize images */
img {
	/* Use browser's image optimization */
	image-rendering: -webkit-optimize-contrast;
	image-rendering: crisp-edges;
}

/* Minimal transitions for performance */

/* Performance hints for list rows */
tbody tr {
	/* Optimize for compositing */
	will-change: opacity, background-color;
	/* Create rendering layer */
	contain: layout style paint;
}

/* Remove will-change when not hovering to save resources */
tbody tr:not(:hover):not(:active) {
	will-change: auto;
}
</style>
