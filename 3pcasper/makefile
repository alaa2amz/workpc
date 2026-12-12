.PHONY: clean
.SECONDARY:
EQYMLS := $(wildcard data/equips/*.yaml)
EQTCLS := $(patsubst data/equips/%.yaml,var/equips/%.tcl,$(EQYMLS))
EQGEOS := $(patsubst data/equips/%.yaml,var/equips/%.g,$(EQYMLS))
LENS := "sh lib/lens.sh"
#EQTCLS := $(patsubst %.yaml,%.tcl,$(EQYMLS))

run: site
	cat .mgedrc run.tcl > temprc ;MGED_RCFILE=temprc mged -c -aogl site.g 

calc: site
	for i in `mged -c site.g ls -r \*.r 2>&1`;do c=$$(($$c+1));echo reid $$i $$c;done|mged -c site.g
	@list=$$(echo 'search -a / -mindepth 1 -regex ".*\.g.*display.*\.r$$" -not -regex secs'|mged -c site.g 2>&1)
	rtweight -d EXAMPLE_DENSITIES site.g $$list
	# rtweight -d EXAMPLE_DENSITIES site.g `mged -c site.g ls -r \*.r 2>&1`

site: site.g

site.g: var/equips.g var/skell.g
	rm -f site.g
	cp var/skell.g site.g
	mged -c site.g dbconcat var/equips.g
	cat var/equips/*.flngs.yaml > var/flngs.yaml

var/equips.g: $(EQGEOS)
	@for f in $^; do \
		mged -c $@ dbconcat -O $$f; \
	done

var/skell.g: var/skell.tcl
	rm -f $@
	cat $< |sh lib/lens.sh  |mged -c $@ 2>&1|tee $@.teelog

var/skell.tcl: data/skell_spec.yaml
	./cas.py skell $< > $@


var/equips/%.g: var/equips/%.tcl
	rm -f $@
	cat $< |sh lib/lens.sh|mged -c $@ 2>&1|tee $@.teelog

var/equips/%.tcl: data/equips/%.yaml data/skell_spec.yaml 
	./cas.py pv $^ > $@

clean:
	rm -fv var/*.g var/*.tcl var/equips/* *.g var/*.yaml

