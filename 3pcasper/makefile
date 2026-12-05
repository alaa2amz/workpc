.PHONY: clean
.SECONDARY:
EQYMLS := $(wildcard data/equips/*.yaml)
EQTCLS := $(patsubst data/equips/%.yaml,var/equips/%.tcl,$(EQYMLS))
EQGEOS := $(patsubst data/equips/%.yaml,var/equips/%.g,$(EQYMLS))
#EQTCLS := $(patsubst %.yaml,%.tcl,$(EQYMLS))

run: site
	cat .mgedrc run.tcl > temprc ;MGED_RCFILE=temprc mged -c -aogl site.g 

site: site.g

site.g: var/equips.g var/skell.g
	rm -f site.g
	cp var/skell.g site.g
	mged -c site.g dbconcat var/equips.g

var/equips.g: $(EQGEOS)
	@for f in $^; do \
		mged -c $@ dbconcat -O $$f; \
	done

var/skell.g: var/skell.tcl
	rm -f $@
	cat $< |mged -c $@;echo $?

var/skell.tcl: data/skell_spec.yaml
	./cas.py skell $< > $@


var/equips/%.g: var/equips/%.tcl
	rm -f $@
	cat $< |mged -c $@;echo $?

var/equips/%.tcl: data/equips/%.yaml data/skell_spec.yaml 
	./cas.py pv $^ > $@

clean:
	rm -fv var/*.g var/*.tcl var/equips/* *.g

